'''
    ******************************************************************************************
      Assembly:                Foo
      Filename:                embedders.py
      Author:                  Terry D. Eppler
      Created:                 09-08-2026
      Last Modified By:        Terry D. Eppler
      Last Modified On:        09-08-2026
    ******************************************************************************************
    <copyright file="embedders.py" company="Terry D. Eppler">

         Foo is a python framework for web scraping information into ML pipelines.

     Permission is hereby granted, free of charge, to any person obtaining a copy
     of this software and associated documentation files (the “Software”),
     to deal in the Software without restriction,
     including without limitation the rights to use,
     copy, modify, merge, publish, distribute, sublicense,
     and/or sell copies of the Software,
     and to permit persons to whom the Software is furnished to do so,
     subject to the following conditions:

     The above copyright notice and this permission notice shall be included in all
     copies or substantial portions of the Software.

     THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
     INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
     FITNESS FOR A PARTICULAR PURPOSE AND NON-INFRINGEMENT.
     IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
     DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
     ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
     DEALINGS IN THE SOFTWARE.

    </copyright>
    <summary>
        LangChain embedding implementations used by Foo document workflows.
    </summary>
    ******************************************************************************************
'''
from __future__ import annotations
from pathlib import Path
from typing import Any, Dict, List, Optional
import config as cfg
from boogr import Error, Logger
from langchain_core.embeddings import Embeddings


def throw_if( name: str, value: object ) -> None:
    """Validate a required runtime value.

    Purpose:
        Ensures required embedding configuration and input values are present before provider or
        local-model work begins.

    Args:
        name (str): Argument name included in validation errors.
        value (object): Runtime value to validate.

    Returns:
        None: This function validates input and does not return a value.
    """
    if value is None:
        raise ValueError( f'Argument "{name}" cannot be empty!' )

    if isinstance( value, str ) and not value.strip( ):
        raise ValueError( f'Argument "{name}" cannot be empty!' )

    if isinstance( value, ( list, tuple, dict, set ) ) and len( value ) == 0:
        raise ValueError( f'Argument "{name}" cannot be empty!' )


class LocalEmbeddings( Embeddings ):
    """LangChain-compatible local GGUF embedding implementation.

    Purpose:
        Adapts Chonky's llama.cpp embedding pattern to LangChain's ``Embeddings`` contract so a
        local GGUF model can be used interchangeably with hosted embedding providers and passed
        directly to Chroma or Pinecone vector stores.

    Attributes:
        model_path (str): Configured GGUF model path.
        client (Any): Lazily initialized llama.cpp client.
        response (object | None): Most recent embedding response.
        texts (List[str]): Texts submitted for embedding.
    """

    model_path: str
    client: Any
    response: object | None
    texts: List[ str ]

    def __init__( self, model_path: str ) -> None:
        """Initialize the local GGUF embedding implementation.

        Purpose:
            Stores the configured model path and initializes lazy llama.cpp client state.

        Args:
            model_path (str): Filesystem path to a local GGUF embedding model.

        Returns:
            None: This method initializes instance state.
        """
        self.model_path = model_path
        self.client = None
        self.response = None
        self.texts = [ ]

    def load( self ) -> None:
        """Load the configured local GGUF model once.

        Purpose:
            Verifies the model path and lazily creates a llama.cpp client configured for
            embedding generation. Repeated calls reuse the loaded client.

        Returns:
            None: This method initializes the local model client when needed.

        Raises:
            Error: Wraps and logs local model loading failures.
        """
        try:
            if self.client is not None:
                return

            path = Path( self.model_path )
            if not path.is_file( ):
                raise FileNotFoundError( f'Local GGUF model not found: {self.model_path}' )

            from llama_cpp import Llama
            self.client = Llama( model_path=self.model_path, embedding=True, verbose=False, )
        except Error:
            raise
        except Exception as e:
            exception = Error( e )
            exception.module = 'embedders'
            exception.cause = 'LocalEmbeddings'
            exception.method = 'load( self ) -> None'
            Logger( ).write( exception )
            raise exception

    def embed_documents( self, texts: List[ str ] ) -> List[ List[ float ] ]:
        """Create embeddings for document text.

        Purpose:
            Generates one local embedding vector for every supplied text value while preserving
            positional correspondence between source chunks and returned vectors.

        Args:
            texts (List[str]): Chunk text values to embed.

        Returns:
            List[List[float]]: One numeric vector for each supplied text value.

        Raises:
            Error: Wraps and logs embedding generation failures.
        """
        try:
            throw_if( 'texts', texts )
            for text in texts:
                throw_if( 'text', text )
            
            self.texts = texts
            self.load( )
            self.response = self.client.create_embedding( self.texts )
            if isinstance( self.response, dict ) and 'data' in self.response:
                vectors = [ item[ 'embedding' ] for item in self.response[ 'data' ] ]
            else:
                vectors = self.response

            if not isinstance( vectors, list ) or len( vectors ) != len( self.texts ):
                raise RuntimeError( 'Local GGUF embedding count does not match the input count.' )

            return vectors
        except Error:
            raise
        except Exception as e:
            exception = Error( e )
            exception.module = 'embedders'
            exception.cause = 'LocalEmbeddings'
            exception.method = 'embed_documents( self, texts: List[ str ] ) -> List[ List[ float ] ]'
            Logger( ).write( exception )
            raise exception

    def embed_query( self, text: str ) -> List[ float ]:
        """Create an embedding for query text.

        Purpose:
            Implements the LangChain query-embedding contract using the same local GGUF model
            used for document embeddings.

        Args:
            text (str): Query text to embed.

        Returns:
            List[float]: Numeric embedding vector for the supplied query.

        Raises:
            Error: Propagates embedding generation failures from embed_documents.
        """
        return self.embed_documents( [ text ] )[ 0 ]

class EmbeddingTokenCounter( ):
    """Count input tokens with the selected embedding model's tokenizer.

    Purpose:
        Resolves provider-specific tokenization for chunk sizing and records token counts that
        correspond to the selected embedding model.

    Attributes:
        provider (str): Selected embedding provider.
        model (str): Selected embedding model identifier.
        model_path (str): Local GGUF model path when selected.
        tokenizer (Any): Lazily initialized local tokenizer.
        client (Any): Lazily initialized provider or local-model client.
        token_counts (Dict[str, int]): Token counts cached during one chunking operation.
    """

    provider: str
    model: str
    model_path: str
    tokenizer: Any
    client: Any
    token_counts: Dict[str, int]
    text: Optional[str]

    def __init__( self, provider: str, model: str, model_path: str = '' ) -> None:
        """Initialize the selected model's token counter.

        Purpose:
            Stores embedding configuration and initializes lazy tokenizer state.

        Args:
            provider (str): Selected embedding provider.
            model (str): Selected embedding model identifier.
            model_path (str): Local GGUF model path when selected.

        Returns:
            None: This method initializes instance state.
        """
        self.provider = provider
        self.model = model
        self.model_path = model_path
        self.tokenizer = None
        self.client = None
        self.token_counts = { }
        self.text = None

    def count_tokens( self, text: str ) -> int:
        """Count text tokens with the selected embedding model tokenizer.

        Purpose:
            Returns an exact provider/model token count for splitter sizing and chunk metadata.
            Google token counts use the provider's count-tokens endpoint.

        Args:
            text (str): Text to tokenize. Empty text returns zero.

        Returns:
            int: Number of input tokens.

        Raises:
            Error: Wraps and logs tokenizer or provider counting failures.
        """
        try:
            if text == '':
                return 0

            throw_if( 'text', text )
            if not isinstance( text, str ):
                raise TypeError( 'text must be a string.' )
            self.text = text
            if self.text in self.token_counts:
                return self.token_counts[ self.text ]

            if self.provider == 'OpenAI':
                import tiktoken

                if self.tokenizer is None:
                    self.tokenizer = tiktoken.encoding_for_model( self.model )
                token_count = len( self.tokenizer.encode_ordinary( self.text ) )
            elif self.provider == 'Hugging Face':
                from transformers import AutoTokenizer

                if self.tokenizer is None:
                    self.tokenizer = AutoTokenizer.from_pretrained( self.model )
                token_count = len( self.tokenizer.encode( self.text, add_special_tokens=True ) )
            elif self.provider == 'Google Generative AI':
                from google import genai

                if self.client is None:
                    self.client = genai.Client( api_key=cfg.GOOGLE_API_KEY )
                response = self.client.models.count_tokens(
                    model=self.model, contents=self.text )
                token_count = response.total_tokens
            elif self.provider == 'Mistral AI':
                from mistral_common.tokens.tokenizers.mistral import MistralTokenizer

                if self.tokenizer is None:
                    self.tokenizer = MistralTokenizer.v1().instruct_tokenizer.tokenizer
                token_count = len( self.tokenizer.encode( self.text ) )
            elif self.provider == 'Local GGUF':
                if self.client is None:
                    throw_if( 'model_path', self.model_path )
                    from llama_cpp import Llama

                    self.client = Llama( model_path=self.model_path, embedding=True,
                        verbose=False )
                token_count = len( self.client.tokenize( self.text.encode( 'utf-8' ),
                    add_bos=True, special=True ) )
            else:
                raise ValueError( f'Unsupported embedding provider: {self.provider}' )

            self.token_counts[ self.text ] = token_count
            return token_count
        except Error:
            raise
        except Exception as e:
            exception = Error( e )
            exception.module = 'embedders'
            exception.cause = 'EmbeddingTokenCounter'
            exception.method = 'count_tokens( self, text: str ) -> int'
            Logger( ).write( exception )
            raise exception


class EmbeddingFactory( ):
    """Factory for Foo's supported LangChain embedding implementations.

    Purpose:
        Creates the selected hosted or local embedding implementation.

    Attributes:
        provider (str): Selected embedding provider.
        model (str): Selected hosted or Hugging Face model.
        model_path (str): Local GGUF model path.
        openai_api_key (str | None): Configured OpenAI credential.
        google_api_key (str | None): Configured Google credential.
        mistral_api_key (str | None): Configured Mistral credential.
    """

    provider: str
    model: str
    model_path: str
    openai_api_key: str | None
    google_api_key: str | None
    mistral_api_key: str | None

    def __init__( self ) -> None:
        """Initialize embedding provider state.

        Purpose:
            Initializes provider selections and credentials obtained from application configuration.

        Returns:
            None: This method initializes instance state.
        """
        self.provider = ''
        self.model = ''
        self.model_path = ''
        self.openai_api_key = cfg.OPENAI_API_KEY
        self.google_api_key = cfg.GOOGLE_API_KEY
        self.mistral_api_key = cfg.MISTRAL_API_KEY

    def create( self, provider: str, model: str, model_path: str = '' ) -> Embeddings:
        """Create the selected LangChain embedding implementation.

        Purpose:
            Resolves hosted OpenAI, Google Generative AI, Mistral AI, Hugging Face, or local
            GGUF embeddings behind one common LangChain ``Embeddings`` interface.

        Args:
            provider (str): Embedding provider selected by the user.
            model (str): Hosted or Hugging Face embedding model name.
            model_path (str): Local GGUF model path used only by the Local GGUF provider.

        Returns:
            Embeddings: Configured LangChain embedding implementation.

        Raises:
            Error: Wraps and logs provider initialization failures.
        """
        try:
            throw_if( 'provider', provider )
            throw_if( 'model', model )
            self.provider = provider
            if self.provider == 'Local GGUF':
                throw_if( 'model_path', model_path )
                self.model_path = model_path
                self.model = model
                return LocalEmbeddings( model_path=self.model_path )

            self.model = model
            self.model_path = model_path
            if self.provider == 'OpenAI':
                from langchain_openai import OpenAIEmbeddings
                return OpenAIEmbeddings( model=self.model, api_key=self.openai_api_key )

            if self.provider == 'Google Generative AI':
                from langchain_google_genai import GoogleGenerativeAIEmbeddings
                return GoogleGenerativeAIEmbeddings( model=self.model, google_api_key=self.google_api_key )

            if self.provider == 'Mistral AI':
                from langchain_mistralai import MistralAIEmbeddings
                return MistralAIEmbeddings( model=self.model, api_key=self.mistral_api_key )

            if self.provider == 'Hugging Face':
                from langchain_huggingface import HuggingFaceEmbeddings
                return HuggingFaceEmbeddings( model_name=self.model )

            raise ValueError( f'Unsupported embedding provider: {self.provider}' )
        except Error:
            raise
        except Exception as e:
            exception = Error( e )
            exception.module = 'embedders'
            exception.cause = 'EmbeddingFactory'
            exception.method = "create( self, **args ) -> Embeddings"
            Logger( ).write( exception )
            raise exception

