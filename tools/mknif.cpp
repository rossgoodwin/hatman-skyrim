// SPDX-License-Identifier: GPL-3.0-only  (links against ousnius/nifly, which is GPL-3.0)
// Reads a plain-text scene description and writes a Skyrim SE NIF (stream 100).
#include "NifFile.hpp"
#include "bhk.hpp"
#include <iostream>
#include <fstream>
#include <map>
using namespace nifly; using namespace std;
static string rs(istream&f){string s;f>>ws;getline(f,s,'|');return s;}
int main(int c,char**v){
 ifstream f(v[1]); NifFile nif; nif.Create(NiVersion::getSSE()); auto& h=nif.GetHeader();
 map<string,uint32_t> node; string cmd; string rootName;
 { auto r=make_unique<BSFadeNode>(); h.ReplaceBlock(0,move(r)); }
 auto root=[&]{return h.GetBlock<NiNode>(0u);};
 root()->flags=0x8000E;
 map<string,vector<string>> sb;
 while(f>>cmd){
  if(cmd=="root"){rootName=rs(f);root()->name.get()=rootName;node[rootName]=0;int bsx;f>>bsx;auto b=make_unique<BSXFlags>();b->name.get()="BSX";b->integerData=bsx;auto id=h.AddBlock(move(b));root()->extraDataRefs.AddBlockRef(id);}
  else if(cmd=="inv"){auto b=make_unique<BSInvMarker>();b->name.get()="INV";f>>b->rotationX>>b->rotationY>>b->rotationZ>>b->zoom;auto id=h.AddBlock(move(b));root()->extraDataRefs.AddBlockRef(id);}
  else if(cmd=="node"){string n=rs(f),p=rs(f);auto b=make_unique<NiNode>();b->name.get()=n;b->flags=0x8008E;auto&t=b->transform.translation;f>>t.x>>t.y>>t.z;auto id=h.AddBlock(move(b));h.GetBlock<NiNode>(node.at(p))->childRefs.AddBlockRef(id);node[n]=id;}
  else if(cmd=="shape"){
   string n=rs(f),parent=rs(f),kind=rs(f),tex=rs(f),ntex=rs(f); uint32_t f1,f2;int aflag,ath;float gloss,spec,er,eg,eb,ea,em,soft;
   f>>hex>>f1>>f2>>dec>>aflag>>ath>>gloss>>spec>>er>>eg>>eb>>ea>>em>>soft; int nv,nt,hasc,nb;f>>nv>>nt>>hasc>>nb;
   vector<Vector3> P(nv),N(nv);vector<Vector2>U(nv);vector<Color4>C(nv);vector<Triangle>T(nt);
   for(int i=0;i<nv;i++){f>>P[i].x>>P[i].y>>P[i].z>>N[i].x>>N[i].y>>N[i].z>>U[i].u>>U[i].v;if(hasc)f>>C[i].r>>C[i].g>>C[i].b>>C[i].a;}
   for(auto&t:T)f>>t.p1>>t.p2>>t.p3;
   auto s=nif.CreateShapeFromData(n,&P,&T,&U,&N); uint32_t sid=nif.GetBlockID(s); s->flags=0x8000E;
   if(hasc)nif.SetColorsForShape(s,C); nif.CalcTangentsForShape(s);
   if(parent!=rootName){auto r=root();vector<uint32_t> ix;r->childRefs.GetIndices(ix);r->childRefs.Clear();for(auto i:ix)if(i!=sid)r->childRefs.AddBlockRef(i);h.GetBlock<NiNode>(node.at(parent))->childRefs.AddBlockRef(sid);}
   if(kind=="lit"){auto sh=h.GetBlock<BSLightingShaderProperty>(s->ShaderPropertyRef());sh->shaderFlags1=f1;sh->shaderFlags2=f2;sh->glossiness=gloss;sh->specularStrength=spec;sh->emissiveColor=Vector3(er,eg,eb);sh->emissiveMultiple=em;sh->bslspShaderType=0;
    auto ts=h.GetBlock(sh->TextureSetRef());ts->textures.resize(9);ts->textures[0].get()=tex;ts->textures[1].get()=ntex;}
   else{auto e=make_unique<BSEffectShaderProperty>();e->shaderFlags1=f1;e->shaderFlags2=f2;e->uvScale=Vector2(1,1);e->sourceTexture.get()=tex;e->textureClampMode=0xFF03;e->falloffStartAngle=1;e->falloffStopAngle=1;e->falloffStartOpacity=1;e->falloffStopOpacity=1;e->baseColor=Color4(er,eg,eb,ea);e->baseColorScale=em;e->softFalloffDepth=soft;
    uint32_t old=s->ShaderPropertyRef()->index;uint32_t ts=h.GetBlock<BSLightingShaderProperty>(old)->TextureSetRef()->index; h.ReplaceBlock(old,move(e)); (void)ts;}
   if(aflag){auto a=make_unique<NiAlphaProperty>();a->flags=aflag;a->threshold=ath;auto id=h.AddBlock(move(a));h.GetBlock<NiShape>(sid)->AlphaPropertyRef()->index=id;}
   if(nb){ s=h.GetBlock<NiShape>(sid); nif.CreateSkinning(s); vector<int> ids; vector<string> names;
    vector<unordered_map<uint16_t,float>> W(nb); vector<Vector3> bp(nb);
    for(int b=0;b<nb;b++){string bn=rs(f);names.push_back(bn);ids.push_back(node.at(bn));f>>bp[b].x>>bp[b].y>>bp[b].z;int k;f>>k;for(int i=0;i<k;i++){int vi;float w;f>>vi>>w;W[b][vi]=w;}}
    nif.SetShapeBoneIDList(s,ids);
    for(int b=0;b<nb;b++){MatTransform m;m.translation=Vector3(-bp[b].x,-bp[b].y,-bp[b].z);nif.SetShapeTransformSkinToBone(s,b,m);
      BoundingSphere bs; Vector3 lo(1e9f,1e9f,1e9f),hi(-1e9f,-1e9f,-1e9f);for(auto&kv:W[b]){Vector3 q=P[kv.first]-bp[b];lo.x=min(lo.x,q.x);lo.y=min(lo.y,q.y);lo.z=min(lo.z,q.z);hi.x=max(hi.x,q.x);hi.y=max(hi.y,q.y);hi.z=max(hi.z,q.z);}
      bs.center=(lo+hi)*.5f;bs.radius=(hi-lo).length()*.5f; nif.SetShapeBoneBounds(n,b,bs); nif.SetShapeBoneWeights(n,b,W[b]);}
    // per-vertex weights in the vertex stream
    vector<vector<pair<float,int>>> vw(nv);for(int b=0;b<nb;b++)for(auto&kv:W[b])vw[kv.first].push_back({kv.second,b});
    for(int i=0;i<nv;i++){sort(vw[i].rbegin(),vw[i].rend());vector<uint8_t> bi;vector<float> ww;for(auto&x:vw[i]){bi.push_back(x.second);ww.push_back(x.first);}nif.SetShapeVertWeights(n,i,bi,ww);}
    nif.UpdateSkinPartitions(s);
    auto old=h.GetBlock<BSDismemberSkinInstance>(s->SkinInstanceRef()); auto ns=make_unique<NiSkinInstance>(); ns->dataRef.index=old->dataRef.index;ns->skinPartitionRef.index=old->skinPartitionRef.index;ns->targetRef.index=0;for(int b=0;b<nb;b++)ns->boneRefs.AddBlockRef(ids[b]); h.ReplaceBlock(s->SkinInstanceRef()->index,move(ns));
   }
   h.GetBlock<NiShape>(sid)->UpdateBounds();
  }
  else if(cmd=="anim"){ string bn=rs(f);float T;int n,ht;f>>T>>n>>ht;auto d=make_unique<NiTransformData>();d->rotationType=LINEAR_KEY;
   for(int i=0;i<n;i++){NiAnimationKey<Quaternion>k;k.type=LINEAR_KEY;f>>k.time>>k.value.w>>k.value.x>>k.value.y>>k.value.z;d->quaternionKeys.push_back(k);
    if(ht){NiAnimationKey<Vector3>t;t.type=LINEAR_KEY;t.time=k.time;f>>t.value.x>>t.value.y>>t.value.z;d->translations.SetInterpolationType(LINEAR_KEY);d->translations.AddKey(t);}}
   auto did=h.AddBlock(move(d));auto ip=make_unique<NiTransformInterpolator>();float m=NiFloatMin;ip->translation=Vector3(m,m,m);ip->rotation=Quaternion(m,m,m,m);ip->scale=m;ip->dataRef.index=did;auto iid=h.AddBlock(move(ip));
   auto ct=make_unique<NiTransformController>();ct->flags=72;ct->frequency=1;ct->phase=0;ct->startTime=0;ct->stopTime=T;ct->targetRef.index=node.at(bn);ct->interpolatorRef.index=iid;auto cid=h.AddBlock(move(ct));h.GetBlock<NiNode>(node.at(bn))->controllerRef.index=cid;}
  else if(cmd=="box"){float x,y,z,mass;uint32_t mat;f>>x>>y>>z>>mass>>mat;const float S=1/69.99125f;x*=S;y*=S;z*=S;
   auto b=make_unique<bhkBoxShape>();b->SetMaterial(mat);b->radius=.01f;b->dimensions=Vector3(x,y,z);auto sid=h.AddBlock(move(b));
   auto r=make_unique<bhkRigidBody>();r->shapeRef.index=sid;r->collisionFilter.layer=4;r->collisionFilterCopy.layer=4;r->broadPhaseType=1;r->rotation.w=1;
   float ix=mass/3*(y*y+z*z),iy=mass/3*(x*x+z*z),iz=mass/3*(x*x+y*y);r->inertiaMatrix[0]=ix*10;r->inertiaMatrix[5]=iy*10;r->inertiaMatrix[10]=iz*10;r->mass=mass;r->linearDamping=.0996094f;r->angularDamping=.0498047f;r->friction=.5f;r->rollingFrictionMult=0;r->numShapeKeysInContactPointProps=3;r->restitution=.4f;r->penetrationDepth=.04f;r->motionSystem=3;r->deactivatorType=1;r->solverDeactivation=2;r->qualityType=4;
   auto rid=h.AddBlock(move(r));auto co=make_unique<bhkCollisionObject>();co->flags=129;co->targetRef.index=0;co->bodyRef.index=rid;auto cid=h.AddBlock(move(co));root()->collisionRef.index=cid;}
  else if(cmd=="hull"){ // static convex collision on its own node: nv, verts, np, planes, material (game units)
   static int k=0;uint32_t mat;int nv,np;f>>mat>>nv;const float S=1/69.99125f;auto b=make_unique<bhkConvexVerticesShape>();b->SetMaterial(mat);b->radius=0;
   for(int i=0;i<nv;i++){Vector4 q;f>>q.x>>q.y>>q.z;q.x*=S;q.y*=S;q.z*=S;q.w=0;b->verts.push_back(q);} f>>np;for(int i=0;i<np;i++){Vector4 q;f>>q.x>>q.y>>q.z>>q.w;q.w*=S;b->normals.push_back(q);}
   auto sid=h.AddBlock(move(b));auto r=make_unique<bhkRigidBody>();r->shapeRef.index=sid;r->collisionFilter.layer=1;r->collisionFilterCopy.layer=1;r->broadPhaseType=1;r->rotation.w=1;r->mass=0;r->linearDamping=.0996094f;r->angularDamping=.0498047f;r->friction=.5f;r->rollingFrictionMult=0;r->restitution=.4f;r->penetrationDepth=.1f;r->motionSystem=5;r->deactivatorType=1;r->solverDeactivation=1;r->qualityType=0;r->numShapeKeysInContactPointProps=3;
   auto rid=h.AddBlock(move(r));auto nd=make_unique<NiNode>();nd->name.get()="Col"+to_string(k++);nd->flags=0x8000E;auto nid=h.AddBlock(move(nd));auto co=make_unique<bhkCollisionObject>();co->flags=129;co->targetRef.index=nid;co->bodyRef.index=rid;auto cid=h.AddBlock(move(co));h.GetBlock<NiNode>(nid)->collisionRef.index=cid;root()->childRefs.AddBlockRef(nid);}
  else {cerr<<"bad cmd "<<cmd<<"\n";return 1;}
 }
 // drop orphaned texture sets left by effect shaders, then let nifly order blocks
 NifSaveOptions o; int r=nif.Save(v[2],o); cout<<v[2]<<" save="<<r<<" blocks="<<h.GetNumBlocks()<<"\n"; return r;}
