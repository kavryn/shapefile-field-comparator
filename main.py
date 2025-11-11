from pathlib import Path

import geopandas
import pandas


def main(outerShpPath: str, innerShpPath: str, innerShpNameField: str, fieldToCompare: str) -> None:
    outerShp = Path(outerShpPath)
    innerShp = Path(innerShpPath)

    if not outerShp.exists() or not innerShp.exists():
        raise FileNotFoundError("One or both shapefile paths do not exist.")

    outerG = geopandas.read_file(outerShp)
    innerG = geopandas.read_file(innerShp)

    # CRS agreement
    if outerG.crs != innerG.crs:
        innerG = innerG.to_crs(outerG.crs)

    # inflate each outer geometry by 0.001, because they are not 100% correct, so need to tweak a little
    outerG['geometry'] = outerG['geometry'].buffer(0.001)

    # Add explicit IDs if none exist
    if "id1" not in outerG.columns:
        outerG = outerG.reset_index().rename(columns={"index": "id1"})
    if "id2" not in innerG.columns:
        innerG = innerG.reset_index().rename(columns={"index": "id2"})

    # Spatial join: find geometries from innerG that lie inside geometries of outerG
    # left: innerG (candidates), right: outerG (containers)
    matches = geopandas.sjoin(
        innerG[["id2", "geometry", innerShpNameField, fieldToCompare]],
        outerG[["id1", "geometry", fieldToCompare]],
        how="left",
        predicate="covered_by"  # g2 covered by g1
    )

    if len(matches) != len(innerG):
        counts = matches['id2'].value_counts()
        one_to_many_matches = matches[matches['id2'].isin(counts[counts > 1].index)]
        print("There are geometries that are part of multiple containers:")
        print(one_to_many_matches)

    # geometry not needed anymore
    matches = matches.drop(columns="geometry")

    # print(matches)

    for row in matches.itertuples():
        if pandas.isna(getattr(row, 'id1')):
            print("No match found for: " + row.__str__())
            continue

        leftName: str = getattr(row, innerShpNameField)
        leftDP: str = getattr(row, f'{fieldToCompare}_left')
        rightDP: str = getattr(row, f'{fieldToCompare}_right')

        if str(leftDP) != str(rightDP):
            print(f"MISMATCH FOUND (Row: {leftName}, Actual {fieldToCompare}: {leftDP}, Expected {fieldToCompare}: {rightDP})")


def compare1910():
    SHP_1910_DP = "data/13_GAL_1910_DP/13_GAL_1910_DP.shp"
    SHP_1910_DC = "data/14_GAL_1910_DC/14_GAL_1910_DC.shp"
    SHP_1910_CmC = "data/15_GAL_1910_CmC/15_GAL_1910_CmC.shp"
    SHP_1910_CmCp = "data/16_GAL_1910_CmCp/16_GAL_1910_CmCp.shp"

    ## DP field
    print("=== 1910. Comparing field 'DP' between DP and DC ===")
    main(SHP_1910_DP, SHP_1910_DC, 'N1910', "DP")

    print("=== 1910. Comparing field 'DP' between DP and CmC ===")
    main(SHP_1910_DP, SHP_1910_CmC, 'N1910_1', "DP")

    print("=== 1910. Comparing field 'DP' between DP and CmCp ===")
    main(SHP_1910_DP, SHP_1910_CmCp, 'N1910_1', "DP")

    ## DC field
    print("=== 1910. Comparing field 'DC' between DC and CmC ===")
    main(SHP_1910_DC, SHP_1910_CmC, 'N1910_1', "DC")

    print("=== 1910. Comparing field 'DC' between DC and CmCp ===")
    main(SHP_1910_DC, SHP_1910_CmCp, 'N1910_1', "DC")

    ## CmC field
    print("=== 1910. Comparing field 'CmC' between CmC and CmCp ===")
    main(SHP_1910_CmC, SHP_1910_CmCp, 'N1910_1', "CmC")

def compare1900():
    SHP_1900_DP = "data/11_GAL_1900_DP/11_GAL_1900_DP.shp"
    SHP_1900_DC = "data/12_GAL_1900_DC/12_GAL_1900_DC.shp"

    ## DP field
    print("=== 1900. Comparing field 'DP' between DP and DC ===")
    main(SHP_1900_DP, SHP_1900_DC, 'N1900', "DP")

def compare1890():
    SHP_1890_DP = "data/09_GAL_1890_DP/09_GAL_1890_DP.shp"
    SHP_1890_DC = "data/10_GAL_1890_DC/10_GAL_1890_DC.shp"

    ## DP field
    print("=== 1890. Comparing field 'DP' between DP and DC ===")
    main(SHP_1890_DP, SHP_1890_DC, 'N1890', "DP")

def compare1880():
    SHP_1880_DP = "data/07_GAL_1880_DP/07_GAL_1880_DP.shp"
    SHP_1880_DC = "data/08_GAL_1880_DC/08_GAL_1880_DC.shp"

    ## DP field
    print("=== 1880. Comparing field 'DP' between DP and DC ===")
    main(SHP_1880_DP, SHP_1880_DC, 'N1880', "DP")

def compare1869():
    SHP_1869_DP = "data/06_GAL_1869_DP/06_GAL_1869_DP.shp"
    SHP_1869_CmC = "data/04_GAL_1869_CmC/04_GAL_1869_CmC.shp"
    SHP_1869_CmCp = "data/05_GAL_1869_CmCp/05_GAL_1869_CmCp.shp"

    ## DP field
    print("=== 1869. Comparing field 'DP' between DP and CmC ===")
    main(SHP_1869_DP, SHP_1869_CmC, 'N1869', "DP")

    print("=== 1869. Comparing field 'DP' between DP and CmCp ===")
    main(SHP_1869_DP, SHP_1869_CmCp, 'N1869', "DP")

    ## CmC field
    print("=== 1869. Comparing field 'CmC' between CmC and CmCp ===")
    main(SHP_1869_CmC, SHP_1869_CmCp, 'N1869', "CmC")

def compare1857():
    SHP_1857_Cr = "data/01_GAL_1857_Cr/01_GAL_1857_Cr.shp"
    SHP_1857_DP = "data/02_GAL_1857_DP/02_GAL_1857_DP.shp"

    ## Cr field
    print("=== 1857. Comparing field 'Cr' between Cr and DP ===")
    main(SHP_1857_Cr, SHP_1857_DP, 'N1857', "Cr")

if __name__ == "__main__":
    pandas.set_option('display.max_columns', None)
    pandas.set_option('display.width', 1000)

    compare1910()
    compare1900()
    compare1890()
    compare1880()
    compare1869()
    compare1857()
