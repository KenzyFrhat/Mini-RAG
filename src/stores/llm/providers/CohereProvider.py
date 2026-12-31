from ..LLMInterface import LLMInterface
import cohere
import logging 
from ..LLMEnums import CoHereEnums, DocumentTypeEnum
import numpy as np


class CoHereProvider(LLMInterface):
    def __init__(self, api_key: str, 
                       default_input_max_characters: int=2000, 
                       default_output_max_tokens: int=1000, 
                       default_gereration_temperature: float=0.1):

        self.api_key= api_key

        self.default_input_max_characters = default_input_max_characters
        self.default_output_max_tokens = default_output_max_tokens
        self.default_gereration_temperature = default_gereration_temperature

        self.gereration_model_id = None

        self.embedding_model_id = None
        self.embedding_size = None

        self.client = cohere.ClientV2(api_key = self.api_key)
        self.logger = logging.getLogger(__name__)
            

    def set_generation_model(self, model_id: str):
        self.generation_model_id = model_id

    def set_embedding_model_id(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size


    def process_text(self, text: str):
        text = text.strip()
        return text[:self.default_input_max_characters]

    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role, 
            "contnet": self.process_text(prompt)
        }


    def generate_text(self, prompt: str, chat_history:list[dict] = [], 
                            max_output_tokens: int=None, temperature: float = None):

        if not self.client: 
            self.logger.error("Cohere client was not set")
            return None

        if not self.generation_model_id:
            self.logger.error("Generation model for CoHere was not set")

        max_output_tokens = self.default_output_max_tokens if not max_output_tokens else max_output_tokens
        temperature = self.default_gereration_temperature if not temperature else temperature

        response = self.client.chat(
                            model=self.model_id,
                            messages= chat_history.append(self.construct_prompt(prompt=prompt, role=CoHereEnums.USER.value)), 
                            temperature = temperature, 
                            max_tokens = max_output_tokens
                        )

        #checkout respose errors 
        
        if not response  or not response.message or not response.message.content :
            self.logger.error("Error while generating text with CoHere")
            return None 

        return response.message.content[0].text


    def embed_text(self, text: str, document_type: str=None):
            
            if not self.client: 
                self.logger.error("CoHere client was not set")
                return None

            if not self.embedding_model_id:
                self.logger.error("Embedding model for CoHere was not set")
                return None

            if document_type == DocumentTypeEnum.DOCUMENT.value: 
               input_type = CoHereEnums.DOCUMENT.value
            elif document_type == DocumentTypeEnum.QUERY.value:
               input_type = CoHereEnums.QUERY.value


            response = self.client.embed(
                texts=[self.process_text(text)],
                model=self.model,
                input_type=input_type, 
                embedding_types=['float'], 
                output_dimension = 1024
            )

            if not response  or not response.embeddings or not response.embeddings.float :
                self.logger.error("Error while embedding text with CoHere")
                return None 
            
            return response.embeddings.float[0]

