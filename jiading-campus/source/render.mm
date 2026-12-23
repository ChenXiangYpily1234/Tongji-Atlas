#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <simd/simd.h>
#include <vector>
#include <cmath>
#include <algorithm>
#include <cstdio>
#include <chrono>
using namespace simd;
struct Camera {float3 eye,f,r,u;float4 par;float2 jitter;float4 lens,area;};
struct Batch { unsigned first,n;float x,y,z,r; };
struct Key {float x,y,z,a,b,mm,focus,blur,exposure,time,id,cx,cz,extent;};
static void check(NSError *err){if(err){NSLog(@"%@",err);exit(2);}}
static void finished(id<MTLCommandBuffer> cmd){[cmd waitUntilCompleted];check(cmd.error);}
int main(int argc,char**argv){@autoreleasepool{
 if(argc<6){fprintf(stderr,"render width samples temporal_samples first exclusive_end [step] [frame_list]\n");return 1;}
 int w=atoi(argv[1]),h=w*9/16,aa=atoi(argv[2]),ts=atoi(argv[3]),lo=atoi(argv[4]),hi=atoi(argv[5]),step=argc>=7?atoi(argv[6]):1;
 std::vector<int> frames;
 if(argc>=8){FILE*f=fopen(argv[7],"r");int i;while(fscanf(f,"%d",&i)==1)frames.push_back(i);fclose(f);}
 else for(int i=lo;i<hi;i+=step)frames.push_back(i);
 id<MTLDevice>d=MTLCreateSystemDefaultDevice();id<MTLCommandQueue> q=[d newCommandQueue];NSError* err=nil;
 NSString *src=[NSString stringWithContentsOfFile:@"light.metal" encoding:NSUTF8StringEncoding error:&err];check(err);
 auto lib=[d newLibraryWithSource:src options:nil error:&err];check(err);
 auto load=[&](NSString*name){
  NSData*data=[NSData dataWithContentsOfFile:name options:NSDataReadingMappedIfSafe error:&err];check(err);
  return [d newBufferWithBytes:data.bytes length:data.length options:MTLResourceStorageModeShared];};
 auto maps=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm width:1024 height:1024 mipmapped:YES];
 maps.textureType=MTLTextureType2DArray;maps.arrayLength=8;maps.storageMode=MTLStorageModeShared;maps.usage=MTLTextureUsageShaderRead;
 auto pbr=[d newTextureWithDescriptor:maps];
 auto skyDesc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA16Float width:4096 height:2048 mipmapped:YES];
 skyDesc.storageMode=MTLStorageModeShared;skyDesc.usage=MTLTextureUsageShaderRead;auto sky=[d newTextureWithDescriptor:skyDesc];
 {auto raw=load(@"pbr.rgba");auto env=load(@"sky.bin");
 for (int i=0;i<8;i++)[pbr replaceRegion:MTLRegionMake2D(0,0,1024,1024) mipmapLevel:0 slice:i withBytes:((uint8_t*)raw.contents)+4194304*i bytesPerRow:4096 bytesPerImage:4194304];
 [sky replaceRegion:MTLRegionMake2D(0,0,4096,2048) mipmapLevel:0 withBytes:env.contents bytesPerRow:32768];
 auto cb=[q commandBuffer];auto enc=[cb blitCommandEncoder];[enc generateMipmapsForTexture:pbr];[enc generateMipmapsForTexture:sky];[enc endEncoding];[cb commit];finished(cb);}
 auto paddle=load(@"paddle.bin"),pigeons=load(@"birds.bin"),gust=load(@"wind.bin");
 auto trees=load(@"trees70.bin"),atlas=load(@"lod.bin"),bounds=load(@"bounds.bin");
 auto limits=(unsigned*)bounds.contents;
 struct Instance {float4 pos,rot;};
 struct Slice {unsigned first,n;};
 auto forest=(Instance*)trees.contents;auto assets=(Slice*)atlas.contents;
 int na=atlas.length/sizeof(Slice),nt=trees.length/sizeof(Instance);
 auto xyz=load(@"positions.bin"),cols=load(@"surfaces.bin"),groups=load(@"groups.bin"),flight=load(@"camera.bin");
 auto keys=(Key*)flight.contents;int count=int(flight.length/sizeof(Key));auto batches=(Batch*)groups.contents;
 int nb=groups.length/sizeof(Batch),nrt=cols.length/8;
 for(int i=0;i<nb;i++)if(batches[i].r<0){nrt=batches[i].first;break;}
 auto gd=[MTLAccelerationStructureTriangleGeometryDescriptor descriptor];auto rays=load(@"ray.bin"),shade=load(@"shade.bin");gd.vertexBuffer=rays;gd.vertexStride=12;gd.triangleCount=rays.length/36;gd.opaque=YES;
 auto desc=[MTLPrimitiveAccelerationStructureDescriptor descriptor];desc.geometryDescriptors=@[gd];desc.usage=MTLAccelerationStructureUsageNone;
 auto sz=[d accelerationStructureSizesWithDescriptor:desc];
 id<MTLAccelerationStructure> scene=[d newAccelerationStructureWithSize:sz.accelerationStructureSize];
 {auto cb=[q commandBuffer];auto enc=[cb accelerationStructureCommandEncoder];
 auto buf=[d newBufferWithLength:sz.buildScratchBufferSize options:MTLResourceStorageModePrivate];
 [enc buildAccelerationStructure:scene descriptor:desc scratchBuffer:buf scratchBufferOffset:0];[enc endEncoding];[cb commit];finished(cb);}
 auto target=[&](int x,int y,MTLPixelFormat fmt,int samples){
  auto t=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:x height:y mipmapped:NO];t.storageMode=MTLStorageModeShared;
  t.usage=MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;
  if(samples>1){t.textureType=MTLTextureType2DMultisample;t.sampleCount=samples;t.storageMode=MTLStorageModeShared;t.usage=MTLTextureUsageRenderTarget;}
  auto r=[d newTextureWithDescriptor:t];
  if(!r){fprintf(stderr,"texture allocation failed %dx%d fmt=%d samples=%d\n",x,y,(int)fmt,samples);exit(2);}
  return r;};
 // RGBA8 is the portable render target on this Metal runtime.  The tone map
 // and temporal accumulation still run in float in the compute pass.
 auto depth=MTLPixelFormatDepth32Float,color=MTLPixelFormatRGBA8Unorm;
 auto dst=target(w,h,color,1),zbuf=target(w,h,depth,1);
 auto ms=aa==1?dst:target(w,h,color,aa),mz=aa==1?zbuf:target(w,h,depth,aa);
 // 4096 shadow atlases keep the full 4K render within the unified-memory
 // budget while preserving the architectural contact shadows.
 auto shadow=target(2048,2048,depth,1),nearMap=target(2048,2048,depth,1);
 auto reflection=target(w,h,color,1),refZ=target(w,h,depth,1);
 auto pipeline=[&](bool sm,bool drops=false,bool mirror=false){
  auto p=[MTLRenderPipelineDescriptor new];p.vertexFunction=[lib newFunctionWithName:sm?@"sunlight":@"project"];
  if(!sm){p.fragmentFunction=[lib newFunctionWithName:(mirror?@"reflectedBoat":drops?@"spray":@"shade")];p.colorAttachments[0].pixelFormat=color;p.rasterSampleCount=mirror?1:aa;}
  if(drops){
      auto blend=p.colorAttachments[0];blend.blendingEnabled=YES;
      blend.sourceRGBBlendFactor=MTLBlendFactorSourceAlpha;blend.destinationRGBBlendFactor=MTLBlendFactorOneMinusSourceAlpha;
      blend.sourceAlphaBlendFactor=MTLBlendFactorOne;blend.destinationAlphaBlendFactor=MTLBlendFactorOneMinusSourceAlpha;
  }
  p.depthAttachmentPixelFormat=depth;
  auto state=[d newRenderPipelineStateWithDescriptor:p error:&err];check(err);return state;};
 auto waterPass=pipeline(false,false,true),light=pipeline(true),mainPass=pipeline(false),sprayPass=pipeline(false,true);
 auto post=[d newComputePipelineStateWithFunction:[lib newFunctionWithName:@"finish"] error:&err];check(err);
 auto bake=[d newComputePipelineStateWithFunction:[lib newFunctionWithName:@"skyField"] error:&err];check(err);
 auto vd=[MTLTextureDescriptor new];
 vd.textureType=MTLTextureType3D;vd.pixelFormat=MTLPixelFormatRGBA16Float;
 vd.width=128;vd.height=128;vd.depth=48;vd.storageMode=MTLStorageModePrivate;
 vd.usage=MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite;
 auto volume=[d newTextureWithDescriptor:vd];
 auto ds=[MTLDepthStencilDescriptor new];ds.depthCompareFunction=MTLCompareFunctionLess;ds.depthWriteEnabled=YES;
 auto test=[d newDepthStencilStateWithDescriptor:ds];ds.depthCompareFunction=MTLCompareFunctionGreater;auto reverse=[d newDepthStencilStateWithDescriptor:ds];
 // LOD is fixed for the length of a shot. Moving the camera never swaps a crown.
 std::vector<std::vector<Instance>> grove(na);
 auto instances=[&](id<MTLRenderCommandEncoder> e,Camera c,int pass,id<MTLBuffer> buffer){
    auto items=(Instance*)buffer.contents+(pass<0?int(c.par.z)*(nt+1):0); unsigned j=1;
    for(int a=0;a<na;a++){
       unsigned first=j;auto mesh=assets[a];
       for(auto obj:grove[a]){
         float sc=obj.rot.z;
         float3 p=float3{obj.pos.x,6.f*sc,obj.pos.z};
         float R=9.6f*sc+.35f;
         if(pass==1 && (fabsf(p.x-c.area.x)>c.area.z*.53f+36.f || fabsf(p.z-c.area.y)>c.area.z*.53f+36.f))continue;
         if(pass<0){
            float3 ray=p-c.eye;float f=dot(ray,c.f),fr=c.par.y;
            if(f<-R||fabsf(dot(ray,c.r))*fr>f+R*(1+fr)||fabsf(dot(ray,c.u))*fr*1.77778f>f+R*(1+fr*1.77778f))continue;
         }
         items[j++]=obj;
       }
       if(j>first)[e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:mesh.first*3 vertexCount:mesh.n*3 instanceCount:j-first baseInstance:first];
    }
 };
 auto instanceBuffer=[&](){return [d newBufferWithLength:(nt+1)*sizeof(Instance)*std::max(ts,5) options:MTLResourceStorageModeShared];};
 id<MTLBuffer> forestBuffer[3]={instanceBuffer(),instanceBuffer(),instanceBuffer()};
 int currentShot=-1;
 fprintf(stderr,"Ready. %d static triangles, %d batches\n",nrt,nb);
 auto t0=std::chrono::steady_clock::now();
 id<MTLBuffer> data[3];id<MTLCommandBuffer> pending[3]={nil,nil,nil};
 for(int s=0;s<3;s++)data[s]=[d newBufferWithLength:w*h*4 options:MTLResourceStorageModeShared];
 auto accum=[d newBufferWithLength:w*h*8 options:MTLResourceStorageModePrivate];
 for(int no=0;no<int(frames.size())+3;no++){@autoreleasepool{
  int slot=no%3;
  if(pending[slot]){finished(pending[slot]);fwrite(data[slot].contents,1,w*h*4,stdout);pending[slot]=nil;}
  if(no>=frames.size())continue;
  int frame=frames[no];
  auto cb=[q commandBuffer];pending[slot]=cb;
  int samples=(keys[frame].id==6 || keys[frame].id==29 || keys[frame].id==41 || keys[frame].id==43 || keys[frame].id==44)?std::max(2,ts):ts;
  for(int sub=0;sub<samples;sub++){
   float f=frame+(keys[frame].id==4?.29f:keys[frame].id==12?.38f:.484f)*((sub+.5f)/samples-.5f);
   Key k=keys[frame];int j2=std::clamp(frame+(f<frame?-1:1),0,count-1);
   if(keys[j2].id==k.id)for(int j=0;j<10;j++){
     float a=((float*)&k)[j]; ((float*)&k)[j]=a+fabsf(f-frame)*(((float*)&keys[j2])[j]-a);
   }
   Camera c;float x=sinf(k.a),z=cosf(k.a),v=sinf(k.b),a=cosf(k.b);
   c.eye={k.x,k.y,k.z};c.f={x*a,v,z*a};c.r={z,0,-x};c.u={-v*x,a,-v*z};
   c.par={k.time,k.mm/18.f,float(sub),float(samples)};
   c.lens={k.focus,k.blur,k.exposure,k.id};c.area={k.cx,k.cz,k.extent,k.id==17?15.f:k.id==7?6.f:0.f};
   if(currentShot!=int(k.id)){
     currentShot=int(k.id);
     auto gi=[cb computeCommandEncoder];[gi setComputePipelineState:bake];
     [gi setAccelerationStructure:scene atBufferIndex:0];[gi setBuffer:shade offset:0 atIndex:1];
     [gi setBytes:&c.area length:sizeof(c.area) atIndex:2];[gi setTexture:volume atIndex:0];[gi setTexture:sky atIndex:1];
     [gi dispatchThreads:MTLSizeMake(128,128,48) threadsPerThreadgroup:MTLSizeMake(8,4,2)];[gi endEncoding];
     for(auto& list:grove)list.clear();
     for(int t=0;t<nt;t++){
       auto tree=forest[t];
       float dist=hypotf(tree.pos.x-k.cx,tree.pos.z-k.cz);
       bool cherry=tree.pos.x<-15 && fabsf(tree.pos.z-426)<11;
       float d=dist/std::clamp(tree.rot.z,.84f,1.23f);
       if(d>1400)continue;
       int tier=d<(cherry?41.f:28.f)?0:d<52.f?1:d<87.f?2:d<189.f?3:4;
       grove[5*int(tree.rot.w)+tier].push_back(tree);
     }
     for(int pass=0;pass<2;pass++){@autoreleasepool{
       auto shadowBuffer=instanceBuffer();
       auto rd=[MTLRenderPassDescriptor renderPassDescriptor];
       rd.depthAttachment.texture=pass?nearMap:shadow;rd.depthAttachment.loadAction=MTLLoadActionClear;rd.depthAttachment.storeAction=MTLStoreActionStore;
       auto e=[cb renderCommandEncoderWithDescriptor:rd];[e setRenderPipelineState:light];[e setDepthStencilState:test];
       float4 area=pass?c.area:float4{0,80,1880,0};
       [e setVertexBuffer:xyz offset:0 atIndex:0];[e setVertexBytes:&area length:sizeof(area) atIndex:1];[e setVertexBuffer:shadowBuffer offset:0 atIndex:2];
       [e setDepthBias:1 slopeScale:1.03 clamp:0.00032];
       [e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3*nrt];
       instances(e,c,pass,shadowBuffer);[e endEncoding];
     }}
   }
   // Centred subpixel offsets give extra spatial coverage during the shutter interval.
   float u=(sub+.5f)/samples-.5f, vj=((sub*(samples-1)%samples)+.5f)/samples-.5f;
   c.jitter={u*1.44f/w,vj*1.12f/h};
   if(k.id==29){
    auto mirror=[MTLRenderPassDescriptor renderPassDescriptor];
    auto col=mirror.colorAttachments[0];col.texture=reflection;col.loadAction=MTLLoadActionClear;col.clearColor=MTLClearColorMake(0,0,0,0);col.storeAction=MTLStoreActionStore;
    mirror.depthAttachment.texture=refZ;mirror.depthAttachment.loadAction=MTLLoadActionClear;mirror.depthAttachment.clearDepth=0;
    auto r=[cb renderCommandEncoderWithDescriptor:mirror];[r setRenderPipelineState:waterPass];[r setDepthStencilState:reverse];
    Camera flipped=c;flipped.lens.w=-29;
    [r setVertexBuffer:xyz offset:0 atIndex:0];[r setVertexBuffer:cols offset:0 atIndex:1];[r setVertexBytes:&flipped length:sizeof(c) atIndex:2];
    [r setVertexBuffer:forestBuffer[slot] offset:0 atIndex:3];[r setVertexBuffer:gust offset:0 atIndex:4];[r setVertexBuffer:gust offset:0 atIndex:5];[r setVertexBuffer:pigeons offset:0 atIndex:6];[r setVertexBuffer:paddle offset:0 atIndex:7];
    [r drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:3*limits[2] vertexCount:3*(limits[1]-limits[2])];[r endEncoding];
   }
   auto rd=[MTLRenderPassDescriptor renderPassDescriptor];
   rd.depthAttachment.clearDepth=0;rd.depthAttachment.texture=mz;rd.depthAttachment.loadAction=MTLLoadActionClear;rd.depthAttachment.storeAction=aa==1?MTLStoreActionStore:MTLStoreActionMultisampleResolve;
   auto ca=rd.colorAttachments[0];ca.texture=ms;ca.loadAction=MTLLoadActionClear;ca.clearColor=MTLClearColorMake(0,0,0,0);ca.storeAction=rd.depthAttachment.storeAction;
   if(aa>1){ca.resolveTexture=dst;rd.depthAttachment.resolveTexture=zbuf;rd.depthAttachment.depthResolveFilter=MTLMultisampleDepthResolveFilterMax;}
   auto e=[cb renderCommandEncoderWithDescriptor:rd];[e setRenderPipelineState:mainPass];[e setDepthStencilState:reverse];
   [e setVertexBuffer:xyz offset:0 atIndex:0];[e setVertexBuffer:cols offset:0 atIndex:1];[e setVertexBytes:&c length:sizeof(c) atIndex:2];
   [e setVertexBuffer:forestBuffer[slot] offset:sub*(nt+1)*sizeof(Instance) atIndex:3];[e setVertexBuffer:gust offset:0 atIndex:4];[e setVertexBuffer:pigeons offset:0 atIndex:6];[e setVertexBuffer:gust offset:0 atIndex:5];
   [e setVertexBuffer:paddle offset:0 atIndex:7];[e setFragmentTexture:reflection atIndex:5];
   [e setFragmentBuffer:pigeons offset:0 atIndex:5];[e setFragmentBuffer:shade offset:0 atIndex:0];[e setFragmentBytes:&c length:sizeof(c) atIndex:1];[e setFragmentAccelerationStructure:scene atBufferIndex:2];[e setFragmentBuffer:gust offset:0 atIndex:3];
   [e setFragmentTexture:volume atIndex:4];[e setFragmentTexture:pbr atIndex:2];[e setFragmentTexture:sky atIndex:3];[e setFragmentTexture:shadow atIndex:0];[e setFragmentTexture:nearMap atIndex:1];
   for(int i=0;i<nb;i++){
     auto b=batches[i];
     if(b.first>=limits[0])break;
     float3 r=float3{b.x,b.y,b.z}-c.eye;float f=dot(r,c.f),fr=c.par.y;
     if(f>-b.r&&fabsf(dot(r,c.r))*fr<f+b.r*(1+fr)&&fabsf(dot(r,c.u))*fr*1.77778<f+b.r*(1+1.77778*fr)){
       [e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:3*b.first vertexCount:3*b.n];
     }
   }
   instances(e,c,-1,forestBuffer[slot]);
   [e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:3*limits[2] vertexCount:3*(limits[1]-limits[2])];
   if(k.id==6)[e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:limits[1]*3 vertexCount:3*(batches[nb-1].first-limits[1]) instanceCount:2];
   if(k.id==43)[e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:batches[nb-1].first*3 vertexCount:3*batches[nb-1].n instanceCount:6];
   [e endEncoding];
   auto co=[cb computeCommandEncoder];[co setComputePipelineState:post];[co setTexture:sky atIndex:2];[co setTexture:nearMap atIndex:3];[co setTexture:dst atIndex:0];[co setTexture:zbuf atIndex:1];
   [co setBuffer:data[slot] offset:0 atIndex:0];[co setBuffer:accum offset:0 atIndex:1];[co setBytes:&c length:sizeof(c) atIndex:2];
   [co dispatchThreads:MTLSizeMake(w,h,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];[co endEncoding];
  }
  [cb commit];
  if(no%15==0||no==frames.size()-1)fprintf(stderr,"frame %d | %d/%zu | %.2fs\n",frame,no+1,frames.size(),std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count());
 }}
}}
