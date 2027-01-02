from qdrant_client import models, QdrantClient
from ..VectorDBInterface  import VectorDBInterface
from ..VectorDBEnums import DistanceMethodEnums
import logging 

class QdrantDBProvider(VectorDBInterface):

    def __init__(self, db_path: str, distance_method: str):
        self.client = None 
        self.db_path = db_path
        self.distance_method = None

        if distance_method == DistanceMethodEnums.COSINE.value:
          self.distance_method == models.Distance.COSINE
        elif distance_method == DistanceMethodEnums.DOT.value :
          self.distance_method =  models.Distance.DOT

        self.logger  = logging.getLogger(__name__)

    def connect(self):
       self.client = QdrantClient(path=self.db_path)

    def disconnect(self):
       self.client = None 

    def is_collection_existed(self, collection_name: str) -> bool:
        return self.client.collection_exists(collection_name=collection_name)


    def list_all_collections(self) -> list:
        return self.client.get_collections()


    def get_collection_info(self, collection_name: str) -> dict:
        return self.client.get_collection(collection_name=collection_name)

    
    def delete_collection(self, collection_name: str):
        if self.is_collection_existed(collection_name):
            return self.client.delete_collection(collection_name=collection_name)

   
    def create_collection(self, collection_name: str,
                          embedding_size: int, 
                          do_reset: bool = False):
        if do_reset: 
            _ = self.delete_collection(collection_name)

        if not self.is_collection_existed(collection_name):
            self.client.create_collection(
            collection_name=collection_name,
            vectors_config=models.VectorParams(
                size=embedding_size,
                distance=self.distance_method,
                datatype=models.Datatype.UINT8,
            ),
        )

            return True

        self.logger.error(f"collection {collection_name} is already exist")
        return False

    
  
    def insert_one(self, collection_name: str, text: str, vector: list, metadata: dict = None, 
                   point_id : str = None) -> bool: 
        
        if not self.is_collection_existed(collection_name):
            self.logger.error(f"Can not insert new record to non-extsted collection: {collection_name}")
            return False

        try:
            _ = self.client.upload_points(
                collection_name=collection_name,
                points=[
                    models.PointStruct(
                        id=point_id,
                        vector=vector,
                        payload={
                            "text": text,
                            "metadata": metadata
                        }
                    )
                ]
            )

            return True
        except Exception as e:
            self.logger.error(f"Error while instring a point: {e}") 




    def insert_many(
        self,
        collection_name: str,
        texts: list[str],
        vectors: list[list[float]],
        all_metadata: list[dict] = None,
        points_ids: list = None,
        batch_size: int = 50,
        parallel: int = 1,
        max_retries: int = 3
    ) -> bool:

        if not self.is_collection_existed(collection_name):
            self.logger.error(
                f"Cannot insert records into non-existing collection: {collection_name}"
            )
            return False

        # Validate input lengths
        n = len(texts)

        if len(vectors) != n:
            self.logger.error("texts and vectors must have the same length")
            return False

        if all_metadata is not None and len(all_metadata) != n:
            self.logger.error("all_metadata length must match texts")
            return False

        if points_ids is not None and len(points_ids) != n:
            self.logger.error("points_ids length must match texts")
            return False

        if batch_size < 1:
            self.logger.error("batch_size must be at least 1")
            return False

        if parallel < 0 or max_retries < 0:
            self.logger.error("parallel and max_retries cannot be negative")
            return False

        def generate_points():

            if all_metadata is None: 
                all_metadata = [None] * len(texts)
            if points_ids is None: 
                points_ids = [None]  * len(texts)

            for i in range(n):

                payload = {"text": texts[i], "metadata" : all_metadata[i]}
                
                yield models.PointStruct(
                    id=points_ids[i],
                    vector=vectors[i],
                    payload=payload
                )

        try: 

            _ = self.client.upload_points(
                collection_name=collection_name,
                points=generate_points(),
                batch_size=batch_size,
                parallel=parallel,
                max_retries=max_retries
            )

            return True
        
        except Exception as e:
            self.logger.error(f"Error while inserting a batch of points: {e}")
            return False 


   
    def search_by_vector(self, collection_name: str, vector: list, limit: int = 5):
        return self.client.query_points(
            collection_name=collection_name,
            query=vector, # <--- Dense vector, 
            with_vectors=True,
            with_payload=True
        )

    







        