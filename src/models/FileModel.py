from .BaseDataModel import BaseDataModel 
from .db_schemas.File import File
from .enums.DataBaseEnum import DataBaseEnum
from bson import ObjectId

class AssetModel(BaseDataModel):
    def __init__(self, db_client: object):
        super().__init__(db_client=db_client)

    @classmethod
    async def create_instance(cls, db_client:object):
        instance = cls(db_client)
        await instance.init_collection()
        return instance

    async def init_collection(self):
        all_collections = await self.db_client.list_collection_names()
        self.collection = self.db_client[
        DataBaseEnum.COLLECTION_ASSET_NAME.value
    ]
        if DataBaseEnum.COLLECTION_ASSET_NAME.value not in all_collections:
            self.collection = self.db_client[
                DataBaseEnum.COLLECTIOCOLLECTION_ASSET_NAMEN_FILE_NAME.value
                ]
           
            indexes = File.get_indexes()
            for index in indexes:
                await self.collection.create_index(
                    index["key"], 
                    name=index["name"], 
                    unique=index["unique"]
                )

    async def insert_file(self, file:File):
        result = await self.collection.insert_one(file.model_dump(by_alias=True, exclude_none=True))
        file.id = result.inserted_id 

        return file

   
    async def get_all_project_assets(self, asset_project_id: str):

        return await self.collection.find({
            "asset_project_id" :  asset_project_id
        }).to_list(length=None)
    
        

  