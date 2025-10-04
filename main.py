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

if __name__ == "__main__":
    pandas.set_option('display.max_columns', None)
    pandas.set_option('display.width', 1000)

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


