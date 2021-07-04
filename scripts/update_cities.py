import json

import geograpy
from geograpy.locator import LocationContext, City, CityList
from geograpy.wikidata import Wikidata


class LocationUpdater(object):

    def __init__(self):
        self.locationContext = LocationContext.fromJSONBackup()
        self.wikidata = Wikidata()

    def update_cities(self, continueAt:int=None):
        '''
        Update the CityList by querying wikidata for cities by region.
        Stores the CityList every 100 regions to prevent data loss

        Args:
            continueAt(int):  Defines the offset for the regions to query

        Returns:
             Nothing
        '''
        jsonStr=""
        total=len(self.locationContext.regions)
        iteration = 0
        if continueAt is not None:
            with open("new_city_backup_final.json", 'r') as file:
                jsonStr=file.read()
            cityList = CityList.fromJSONBackup(jsonStr=jsonStr)
            iteration=continueAt
        cityIDs=[city.wikidataid for city in self.locationContext.cities]

        for regionIter in self.locationContext.regions[iteration:]:
            iteration+=1
            region_wikidataid = regionIter.wikidataid
            cities_of_region=[]
            try:
                cities_of_region=self.wikidata.getCities(region=region_wikidataid)
            except Exception as e:
                name = regionIter.iso if 'iso' in regionIter.__dict__ else regionIter.name
                print(f"{iteration}/{total}    Region: {name}Query timeout")
                continue
            for cityRecord in cities_of_region:
                if 'city' in cityRecord:
                    wikidataid = Wikidata.getWikidataId(cityRecord['city'])
                    cityList.updateCity(wikidataid, cityRecord)
            name = regionIter.iso if 'iso' in regionIter.__dict__ else regionIter.name
            print(f"{iteration}/{total}    Region: {name}")
            if iteration%100==0:
                cityList.storeToJsonFile("new_city_backup", True)
        cityList.storeToJsonFile("new_city_backup_final", True)

if __name__ == '__main__':
    updater=LocationUpdater()
    updater.update_cities()