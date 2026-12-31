// SPDX-License-Identifier: GPL-3.0-only  (links against ousnius/nifly, which is GPL-3.0)
#include "NifFile.hpp"
#include <fstream>
#include <iostream>
using namespace nifly;using namespace std;
int main(int c,char**v){NifFile n;n.Load(v[1]);auto&h=n.GetHeader();ofstream o(v[2]);
 for(uint32_t i=0;i<h.GetNumBlocks();i++){auto k=h.GetBlock<NiNode>(i);if(!k)continue;auto p=n.GetParentNode(k);auto t=k->transform.translation;o<<"N|"<<k->name.get()<<"|"<<(p?p->name.get():"")<<"|"<<t.x<<" "<<t.y<<" "<<t.z<<"\n";
  auto tc=h.GetBlock<NiTransformController>(k->controllerRef.index);if(tc){auto ip=h.GetBlock<NiTransformInterpolator>(tc->interpolatorRef.index);auto d=h.GetBlock(ip->dataRef);o<<"K|"<<k->name.get()<<"|"<<tc->stopTime<<"|";for(auto&q:d->quaternionKeys)o<<q.time<<" "<<q.value.w<<" "<<q.value.x<<" "<<q.value.y<<" "<<q.value.z<<" ";o<<"|";for(uint32_t j=0;j<d->translations.GetNumKeys();j++){auto t=d->translations.GetKey(j);o<<t.time<<" "<<t.value.x<<" "<<t.value.y<<" "<<t.value.z<<" ";}o<<"\n";}}
 for(auto s:n.GetShapes()){auto p=n.GetParentNode(s);vector<Vector3>P,T;vector<Vector2>U;vector<Triangle>F;n.GetVertsForShape(s,P);n.GetUvsForShape(s,U);n.GetTangentsForShape(s,T);auto N=n.GetNormalsForShape(s);s->GetTriangles(F);
  o<<"S|"<<s->name.get()<<"|"<<p->name.get()<<"|"<<P.size()<<"|"<<F.size()<<"|";vector<string>b;n.GetShapeBoneList(s,b);for(auto&x:b)o<<x<<";";string tx;n.GetTextureSlot(s,tx,0);o<<"|"<<tx<<"\n";
  for(size_t i=0;i<P.size();i++)o<<P[i].x<<" "<<P[i].y<<" "<<P[i].z<<" "<<(*N)[i].x<<" "<<(*N)[i].y<<" "<<(*N)[i].z<<" "<<U[i].u<<" "<<U[i].v<<"\n";for(auto&t:F)o<<t.p1<<" "<<t.p2<<" "<<t.p3<<"\n";
  if(b.size()){auto si=h.GetBlock<NiSkinInstance>(s->SkinInstanceRef());auto sp=h.GetBlock(si->skinPartitionRef);auto sd=h.GetBlock(si->dataRef);
   for(auto&bd:sd->bones){auto t=bd.boneTransform.translation;o<<t.x<<" "<<t.y<<" "<<t.z<<" ";}o<<"\n";
   // GPU weights come from the partition vertex stream and the partition's own bone palette
   o<<sp->partitions.size()<<"\n";size_t tt=0;for(auto&q:sp->partitions){tt+=q.numTriangles;cerr<<s->name.get()<<" partition verts "<<q.numVertices<<" tris "<<q.numTriangles<<" bones "<<q.bones.size()<<"\n";}
   for(auto&x:sp->vertData){for(int j=0;j<4;j++)o<<x.weights[j]<<" "<<int(x.weightBones[j])<<" ";o<<"\n";}}}
}
