from ..LLMInterface import LLMInterface
from openai import OpenAI
import logging 
from ..LLMEnums import OpenAIEnums

class OpenAIProvider(LLMInterface):

    def __init__(self, api_key: str, api_url: str=None, 
                       default_input_max_characters: int=2000, 
                       default_output_max_tokens: int=1000, 
                       default_gereration_temperature: float=0.1):
        
        self.api_key= api_key
        self.api_url = api_url 

        self.default_input_max_characters = default_input_max_characters
        self.default_output_max_tokens = default_output_max_tokens
        self.default_gereration_temperature = default_gereration_temperature

        self.gereration_model_id = None

        self.embedding_model_id = None
        self.embedding_size = None

        self.client = OpenAI(
            api_key = self.api_key, 
            api_url = self.api_url, 

        )

        self.logger = logging.getLogger(__name__)


    def set_generation_model_id(self, model_id: str):
        self.generation_model_id = model_id

    def set_embedding_model_id(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size


    def process_text(self, text: str):
        text = text.strip()
        return text[:self.default_input_max_characters]
    

    def generate_text(self, prompt: str, chat_history:list = [], 
                            max_output_tokens: int=None, temperature: float = None):

        if not self.client : 
            self.logger.error("OpenAI client was not set")
            return None

        if not self.generation_model_id: 
            self.logger.error("Generation model for OpenAI was not set")
            return None

        max_output_tokens = self.default_output_max_tokens if not max_output_tokens else max_output_tokens
        temperature = self.default_gereration_temperature if not temperature else temperature

        chat_history.append(self.construct_prompt(prompt=prompt, role=OpenAIEnums.USER.value))

        response = self.client.chat.completions.create(model= self.generation_model_id, 
                                                       messages = chat_history, 
                                                       max_tokens = max_output_tokens, 
                                                       temperature = temperature )

        if not response or not response.choices or not response.choices[0].message: 
            self.logger.error("Error while generating text with OpenAI")
            return None

        return response.choices[0].message.content
    

    
    def embed_text(self, text: str, document_type: str=None):
        
        if not self.client : 
            self.logger.error("OpenAI client was not set")
            return None

        if not self.embedding_model_id: 
            self.logger.error("Embedding model for OpenAI was not set")
            return None
        
        try:
            response = self.client.embeddings.create(
                model=self.embedding_model_id,
                input=text,
                encoding_format="float"
            )

            if not response or not response.data:
                self.logger.error("Error while embedding text with OpenAI")
                return None

            embedding = response.data[0].embedding

            if not embedding:
                self.logger.error("Empty embedding returned by OpenAI")
                return None

            return embedding

        except Exception as e:
            self.logger.exception(f"OpenAI embedding failed: {e}")
            return None


    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role, 
            "contnet": self.process_text(prompt)
        }