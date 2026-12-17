
from vector_store.client import create_file_search_store


if __name__ == "__main__":
    store_name = create_file_search_store()
    print(f"\nAI_STORE_ID={store_name}")
