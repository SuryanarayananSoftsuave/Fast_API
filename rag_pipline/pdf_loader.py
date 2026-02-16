from langchain.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chat_models import init_chat_model


async def pdf_loader(path):
    import tiktoken

    tokenizer = tiktoken.get_encoding("cl100k_base")

    def token_length(text):
        return len(tokenizer.encode(text))

    loader = PyPDFLoader(path)
    document = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200, length_function=token_length)
    chunck_documents = text_splitter.split_documents(document)
    return chunck_documents