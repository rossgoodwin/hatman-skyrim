use esplugin::*;use std::path::Path;
fn main(){let mut p=Plugin::new(GameId::SkyrimSE,Path::new("mod/HatMan.esp"));p.parse_file(ParseOptions::whole_plugin()).expect("parse");
println!("valid={} light={} masters={:?} version={:?} records={:?} desc={:?} valid_as_light={:?}",Plugin::is_valid(GameId::SkyrimSE,Path::new("mod/HatMan.esp"),ParseOptions::whole_plugin()),p.is_light_plugin(),p.masters(),p.header_version(),p.record_and_group_count(),p.description(),p.is_valid_as_light_plugin());}
