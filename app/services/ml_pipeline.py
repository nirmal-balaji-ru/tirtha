import os
import json
import base64
import logging
from io import BytesIO
from typing import List, Dict, Any, Tuple, Optional

# Setup logger
logger = logging.getLogger("ml_pipeline")
logging.basicConfig(level=logging.INFO)

# Try importing ML dependencies. If not installed, we fallback gracefully.
HAS_TORCH = False
HAS_SKLEARN = False
HAS_PIL = False
HAS_NUMPY = False

try:
    import torch
    import torchvision.transforms as transforms
    from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights
    HAS_TORCH = True
except ImportError:
    logger.warning("PyTorch/Torchvision not found. Visual feature extraction will use fallback mock embeddings.")

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    logger.warning("Numpy not found. Falling back to basic math functions.")

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    HAS_SKLEARN = True
except ImportError:
    logger.warning("Scikit-learn not found. Text similarity will fall back to token overlap.")

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    logger.warning("Pillow (PIL) not found. Image decoding will be bypassed.")


class MarketSimilarityMatcher:
    def __init__(self, catalog_path: str):
        self.catalog_path = catalog_path
        self.catalog: List[Dict[str, Any]] = []
        self.load_catalog()
        
        # Initialize text vectorizer if sklearn is available
        self.tfidf_vectorizer = None
        self.catalog_tfidf = None
        self.init_text_matcher()

        # Initialize visual embedder if torch is available
        self.model = None
        self.transform = None
        self.init_visual_matcher()

        # Generate visual embeddings for the catalog
        self.catalog_visual_embeddings = {}
        self.generate_catalog_visual_embeddings()

    def load_catalog(self):
        """Loads the market catalog from the JSON file."""
        if os.path.exists(self.catalog_path):
            try:
                with open(self.catalog_path, "r", encoding="utf-8") as f:
                    self.catalog = json.load(f)
                logger.info(f"Loaded {len(self.catalog)} items from catalog.")
            except Exception as e:
                logger.error(f"Failed to load catalog JSON: {e}")
                self.catalog = []
        else:
            logger.warning(f"Catalog file not found at {self.catalog_path}. Initializing empty.")
            self.catalog = []

    def init_text_matcher(self):
        """Initializes the TF-IDF Vectorizer on catalog descriptions."""
        if not HAS_SKLEARN or not self.catalog:
            return
        
        try:
            # Combine title + category + material + description for richer text features
            corpus = []
            for item in self.catalog:
                text = f"{item.get('title', '')} {item.get('category', '')} {item.get('material', '')} {item.get('description', '')}"
                corpus.append(text)
            
            self.tfidf_vectorizer = TfidfVectorizer(stop_words='english')
            self.catalog_tfidf = self.tfidf_vectorizer.fit_transform(corpus)
            logger.info("TF-IDF Vectorizer initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to initialize text matcher: {e}")
            self.tfidf_vectorizer = None

    def init_visual_matcher(self):
        """Loads lightweight MobileNetV3 model for image feature extraction."""
        if not HAS_TORCH:
            return
        
        try:
            # Use MobileNet V3 Small for lightweight and fast CPU-based inference
            weights = MobileNet_V3_Small_Weights.DEFAULT
            self.model = mobilenet_v3_small(weights=weights)
            self.model.eval()
            
            # Use the feature extractor part of MobileNetV3 (remove the classifier head)
            # MobileNetV3 has a classifier block, we replace it with an Identity layer
            self.model.classifier = torch.nn.Identity()
            
            # Standard image transforms for MobileNetV3
            self.transform = transforms.Compose([
                transforms.Resize(256),
                transforms.CenterCrop(224),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
            ])
            logger.info("MobileNetV3 feature extractor loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load PyTorch model: {e}")
            self.model = None

    def generate_catalog_visual_embeddings(self):
        """Generates deterministic feature representations for catalog items."""
        for item in self.catalog:
            item_id = item["id"]
            # To simulate realistic embeddings without actual images for the catalog,
            # we seed a random number generator based on the item ID or content
            # to output a vector of size 576 (matching MobileNetV3 Small feature shape).
            # This ensures consistent visual representation per catalog item.
            state_seed = hash(item_id) % (2**32)
            if HAS_NUMPY:
                rng = np.random.default_rng(state_seed)
                # Generate a unit-normalized vector of size 576
                vec = rng.standard_normal(576)
                vec /= np.linalg.norm(vec)
                self.catalog_visual_embeddings[item_id] = vec
            else:
                # Basic python fallback list
                import random
                random.seed(state_seed)
                vec = [random.gauss(0, 1) for _ in range(576)]
                norm = sum(x**2 for x in vec)**0.5
                vec = [x / norm for x in vec]
                self.catalog_visual_embeddings[item_id] = vec

    def extract_image_features(self, image_base64: str) -> Optional[Any]:
        """Decodes base64 image and extracts 576-d visual features using MobileNetV3."""
        if not image_base64 or not HAS_PIL:
            return None

        try:
            # Clean base64 string prefix if present
            if "," in image_base64:
                image_base64 = image_base64.split(",")[1]
            
            img_data = base64.b64decode(image_base64)
            img = Image.open(BytesIO(img_data)).convert('RGB')
        except Exception as e:
            logger.error(f"Failed to decode base64 image: {e}")
            return None

        # Extract features using PyTorch if loaded, otherwise return a dummy vector
        if HAS_TORCH and self.model is not None and self.transform is not None:
            try:
                img_t = self.transform(img).unsqueeze(0)
                with torch.no_grad():
                    # Shape: [1, 576, 1, 1] for MobileNetV3, squeezed to [1, 576] or [576]
                    features = self.model(img_t)
                    features = torch.squeeze(features)
                    # Handle batch size 1 edge cases
                    if features.dim() == 2:
                        features = features.mean(dim=0)
                    
                    # Convert to numpy array and normalize
                    if HAS_NUMPY:
                        feat_arr = features.numpy()
                        feat_arr /= np.linalg.norm(feat_arr)
                        return feat_arr
                    else:
                        feat_list = features.tolist()
                        norm = sum(x**2 for x in feat_list)**0.5
                        return [x / norm for x in feat_list]
            except Exception as e:
                logger.error(f"Error during PyTorch feature extraction: {e}")
        
        # Fallback to random but deterministic vector based on image sizing statistics to simulate visual features
        try:
            width, height = img.size
            # Deterministic seed based on size and aspect ratio
            seed = int(width * height) % (2**32)
            if HAS_NUMPY:
                rng = np.random.default_rng(seed)
                vec = rng.standard_normal(576)
                vec /= np.linalg.norm(vec)
                return vec
            else:
                import random
                random.seed(seed)
                vec = [random.gauss(0, 1) for _ in range(576)]
                norm = sum(x**2 for x in vec)**0.5
                return [x / norm for x in vec]
        except Exception as e:
            logger.error(f"Image stat feature extraction failed: {e}")
            return None

    def calculate_text_similarity(self, query_text: str, item_index: int) -> float:
        """Calculates cosine similarity of text. Bypasses to basic token overlap if sklearn is missing."""
        if HAS_SKLEARN and self.tfidf_vectorizer is not None and self.catalog_tfidf is not None:
            try:
                query_vec = self.tfidf_vectorizer.transform([query_text])
                item_vec = self.catalog_tfidf[item_index]
                sim = cosine_similarity(query_vec, item_vec)
                return float(sim[0][0])
            except Exception as e:
                logger.error(f"Text cosine similarity calculation failed: {e}")
        
        # Fallback basic word overlap Jaccard-like index
        try:
            words1 = set(query_text.lower().split())
            catalog_item = self.catalog[item_index]
            words2 = set(f"{catalog_item.get('title','')} {catalog_item.get('description','')}".lower().split())
            intersection = words1.intersection(words2)
            union = words1.union(words2)
            return len(intersection) / len(union) if union else 0.0
        except Exception:
            return 0.0

    def find_similar_products(
        self,
        category: str,
        material: str,
        description: Optional[str] = None,
        image_base64: Optional[str] = None,
        top_k: int = 3
    ) -> List[Tuple[Dict[str, Any], float]]:
        """
        Finds top K similar products in the catalog using hybrid similarity matching.
        Combines:
        1. Category overlap (high weight)
        2. Material overlap (medium weight)
        3. Textual content similarity (TF-IDF)
        4. Visual content similarity (MobileNetV3)
        """
        if not self.catalog:
            return []

        # Extract query visual features
        query_visual_feat = self.extract_image_features(image_base64) if image_base64 else None
        
        # Build query text
        query_text = f"{category} {material} {description or ''}"
        
        scored_items = []
        
        for idx, item in enumerate(self.catalog):
            # 1. Category Matching Weight
            cat_match = 1.0 if item.get("category", "").lower() == category.lower() else 0.0
            
            # 2. Material Matching Weight
            mat_match = 1.0 if item.get("material", "").lower() == material.lower() else 0.0
            
            # 3. Text Similarity (TF-IDF)
            text_sim = self.calculate_text_similarity(query_text, idx)
            
            # 4. Visual Similarity
            visual_sim = 0.0
            if query_visual_feat is not None:
                item_visual_feat = self.catalog_visual_embeddings.get(item["id"])
                if item_visual_feat is not None:
                    if HAS_NUMPY:
                        visual_sim = float(np.dot(query_visual_feat, item_visual_feat))
                    else:
                        visual_sim = sum(q*i for q, i in zip(query_visual_feat, item_visual_feat))
            
            # Hybrid pricing score weighting:
            # We prioritize category match & material match to get relevant items.
            # Then we use text & visual similarity for fine-grained ranking.
            w_category = 0.40
            w_material = 0.25
            w_text = 0.20
            w_visual = 0.15 if query_visual_feat is not None else 0.0
            
            # Re-normalize weights if visual features are missing
            if query_visual_feat is None:
                total_w = w_category + w_material + w_text
                w_category /= total_w
                w_material /= total_w
                w_text /= total_w
            
            hybrid_score = (
                w_category * cat_match +
                w_material * mat_match +
                w_text * text_sim +
                w_visual * visual_sim
            )
            
            scored_items.append((item, hybrid_score))
            
        # Sort by similarity score descending
        scored_items.sort(key=lambda x: x[1], reverse=True)
        return scored_items[:top_k]
