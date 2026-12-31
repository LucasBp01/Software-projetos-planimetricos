"""Verificações de referência e comparação entre medidas planas e geodésicas."""
from pyproj import CRS, Transformer, Proj
from model import calculate

def inspect_project(p):
    area,per,sides=calculate(p)
    if not p.epsg:
        raise ValueError("Referencial SIRGAS 2000 / UTM Sul não suportado.")
    crs=CRS.from_epsg(p.epsg)
    geographic=crs.geodetic_crs
    inverse=Transformer.from_crs(crs,geographic,always_xy=True)
    geod=geographic.get_geod()
    projection=Proj(crs)
    lon,lat=inverse.transform([v.e for v in p.vertices],[v.n for v in p.vertices],errcheck=True)
    if any(y>=0 or y < -80 for y in lat):
        raise ValueError("Coordenadas fora da cobertura UTM Sul.")
    warnings=[]
    west=-180+(p.zone-1)*6
    east=west+6
    if any(x<west or x>east for x in lon):
        warnings.append("Há vértices fora dos limites longitudinais nominais do fuso.")
    if any(not 100000<=v.e<=900000 for v in p.vertices):
        warnings.append("Confira os valores de coordenada E e o fuso informado.")
    factors=projection.get_factors(lon,lat,errcheck=True)
    geod_area,geod_per=geod.polygon_area_perimeter(lon,lat)
    geod_area=abs(geod_area)
    rows=[]
    for i,side in enumerate(sides):
        j=(i+1)%len(sides)
        az,_,distance=geod.inv(lon[i],lat[i],lon[j],lat[j])
        rows.append({"side":side["a"].name+" - "+side["b"].name,
                     "grid_distance":side["distance"],"geod_distance":distance,
                     "grid_azimuth":side["angle"],"geod_azimuth":az%360,
                     "convergence":factors.meridian_convergence[i],
                     "scale":factors.meridional_scale[i]})
        if side["distance"]<0.1:
            warnings.append("Segmento menor que 0,10 m: "+rows[-1]["side"])
    return {"epsg":p.epsg,"area_grid":area,"area_geod":geod_area,
            "per_grid":per,"per_geod":geod_per,"rows":rows,"warnings":warnings}

def format_report(report):
    from documents import num
    lines=[f"Referencial EPSG:{report['epsg']}",
           f"Área de quadrícula: {num(report['area_grid'])} m²",
           f"Área geodésica: {num(report['area_geod'])} m²",
           f"Diferença geodésica - quadrícula: {num(report['area_geod']-report['area_grid'])} m²",
           f"Perímetro de quadrícula: {num(report['per_grid'])} m",
           f"Perímetro geodésico: {num(report['per_geod'])} m",
           f"Diferença: {num(report['per_geod']-report['per_grid'],3)} m","",
           "SEGMENTOS"]
    for r in report["rows"]:
        lines.extend([r["side"],
            f"  Distância quadrícula {num(r['grid_distance'],3)} m | geodésica {num(r['geod_distance'],3)} m",
            f"  Azimute quadrícula {num(r['grid_azimuth'],6)}° | geodésico {num(r['geod_azimuth'],6)}°",
            f"  Convergência na origem {num(r['convergence'],6)}° | fator de escala {r['scale']:.8f}"])
    lines.extend(["","AVISOS",*(report["warnings"] or ["Nenhum aviso nas verificações básicas."]),
                  "Medidas geodésicas sobre o elipsoide. A validação não substitui a conferência do levantamento."])
    return "\n".join(lines)
