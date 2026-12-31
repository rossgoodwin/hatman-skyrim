// SPDX-License-Identifier: GPL-3.0-only  (links against ousnius/nifly, which is GPL-3.0)
#include "NifFile.hpp"
#include "bhk.hpp"
#include <iostream>
using namespace nifly;
int main(int c,char**v){NifFile n; std::cout<<"load "<<n.Load(v[1])<<" unk "<<n.HasUnknown()<<"\n"; auto&h=n.GetHeader();
 std::cout<<h.GetVersion().GetVersionInfo()<<"\n";
 for(uint32_t i=0;i<h.GetNumBlocks();i++){auto o=h.GetBlock<NiObject>(i); std::cout<<i<<" "<<o->GetBlockName()<<" sz"<<h.GetBlockSize(i);
  if(auto a=dynamic_cast<NiObjectNET*>(o)){std::cout<<" '"<<a->name.get()<<"' ctl="<<a->controllerRef.index;}
  if(auto a=dynamic_cast<NiAVObject*>(o)){std::cout<<" flags="<<std::hex<<a->flags<<std::dec<<" t="<<a->transform.translation.x<<","<<a->transform.translation.y<<","<<a->transform.translation.z<<" s="<<a->transform.scale;}
  std::vector<uint32_t> r; std::set<NiRef*> rs; o->GetChildRefs(rs); std::cout<<" refs:"; for(auto x:rs) if(x->index!=NIF_NPOS) std::cout<<x->index<<" ";
  if(auto s=dynamic_cast<NiTimeController*>(o)) std::cout<<" fl="<<s->flags<<" f="<<s->frequency<<" "<<s->startTime<<"-"<<s->stopTime<<" tgt="<<s->targetRef.index;
  if(auto s=dynamic_cast<NiControllerSequence*>(o)){std::cout<<" seq "<<s->name.get()<<" cyc="<<s->cycleType<<" w="<<s->weight<<" f="<<s->frequency<<" "<<s->startTime<<"-"<<s->stopTime<<" acc="<<s->accumRootName.get()<<" n="<<s->controlledBlocks.size()<<" grow="<<s->arrayGrowBy; int k=0; for(auto&b:s->controlledBlocks) if(k++<4) std::cout<<"\n     cb interp="<<b.interpolatorRef.index<<" ctl="<<b.controllerRef.index<<" pr="<<(int)b.priority<<" "<<b.nodeName.get()<<"|"<<b.propType.get()<<"|"<<b.ctrlType.get()<<"|"<<b.ctrlID.get()<<"|"<<b.interpID.get();}
  if(auto s=dynamic_cast<BSXFlags*>(o)) std::cout<<" bsx="<<s->integerData;
  if(auto s=dynamic_cast<NiStringExtraData*>(o)) std::cout<<" str="<<s->stringData.get();
  if(auto s=dynamic_cast<NiTextKeyExtraData*>(o)) for(auto&k:s->textKeys) std::cout<<" ["<<k.time<<" "<<k.value.get()<<"]";
  if(auto s=dynamic_cast<BSShaderProperty*>(o)){ std::cout<<std::hex<<" f1="<<s->shaderFlags1<<" f2="<<s->shaderFlags2<<std::dec<<" type="<<s->GetShaderType();}
  if(auto s=dynamic_cast<NiAlphaProperty*>(o)) std::cout<<" af="<<s->flags<<" th="<<(int)s->threshold;
  if(auto s=dynamic_cast<BSShaderTextureSet*>(o)) for(auto&t:s->textures) std::cout<<" "<<t.get();
  std::cout<<"\n";}
 for(auto s:n.GetShapes()) {std::cout<<s->name.get()<<" v"<<s->GetNumVertices()<<" t"<<s->GetNumTriangles()<<" skinned"<<s->IsSkinned()<<"\n";}
}
