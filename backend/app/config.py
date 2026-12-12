from __future__ import annotations

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ML_DIR = BASE_DIR / "ml"
DATA_DIR = ML_DIR / "data"
RAW_IMAGES_DIR = DATA_DIR / "raw_images"
GALLERY_IMAGES_DIR = DATA_DIR / "gallery_images"
ARTIFACTS_DIR = ML_DIR / "artifacts"
PLOTS_DIR = ARTIFACTS_DIR / "plots"

TABULAR_CSV_PATH = DATA_DIR / "iris_tabular.csv"
IMAGE_MANIFEST_PATH = DATA_DIR / "image_manifest.csv"
GALLERY_MANIFEST_PATH = DATA_DIR / "gallery_manifest.json"

TABULAR_MODEL_PATH = ARTIFACTS_DIR / "tabular_model.joblib"
TABULAR_METRICS_PATH = ARTIFACTS_DIR / "tabular_metrics.json"
IMAGE_MODEL_PATH = ARTIFACTS_DIR / "image_model.pt"
IMAGE_METRICS_PATH = ARTIFACTS_DIR / "image_metrics.json"

SPECIES_KEYS = ["setosa", "versicolor", "virginica"]

SPECIES_INFO = {
    "setosa": {
        "key": "setosa",
        "display_name": "Iris Setosa",
        "scientific_name": "Iris setosa",
        "common_names": ["Beachhead Iris", "Bristle-pointed Iris"],
        "family": "Iridaceae",
        "native_region": "Alaska, Northern Canada, Eastern Siberia, Northern Japan",
        "common_colours": ["Violet-Blue", "Purple", "Lavender", "Occasional White"],
        "short_summary": (
            "A compact, cold-hardy iris distinguished by noticeably tiny, bristle-like upright petals "
            "(standards) and broad, brightly patterned sepals (falls)."
        ),
        "physical_characteristics": (
            "Forms neat clumps 20–60 cm tall with slender sword-shaped basal leaves. Flowers are typically "
            "6–8 cm wide with rich violet-blue to purple outer sepals marked by a pale yellow or white "
            "signal patch veined in deep purple."
        ),
        "sepal_petal_differences": (
            "Unlike Iris versicolor and Iris virginica, Iris setosa has dramatically reduced inner petals "
            "(standards) that measure only 1.0–1.9 cm in Fisher's dataset and often look like tiny "
            "pointed bristles between the wide, drooping sepals."
        ),
        "distinction_guide": (
            "Easiest of the three to separate by measurements: petal length is under 2.0 cm and petal width "
            "is under 0.6 cm. Visually, look for the almost-absent upright inner petals compared to the large "
            "three spreading falls."
        ),
        "interesting_facts": [
            "Thrives in subarctic coastal meadows and rocky shorelines where few other irises survive.",
            "Its dramatically smaller petals give it near-linear separability in Ronald Fisher's 1936 dataset.",
            "Served as one of the foundational benchmark classes in Edgar Anderson's 1935 Gaspé Peninsula botanical survey.",
        ],
    },
    "versicolor": {
        "key": "versicolor",
        "display_name": "Iris Versicolor",
        "scientific_name": "Iris versicolor",
        "common_names": ["Harlequin Blueflag", "Larger Blue Flag", "Northern Blue Flag"],
        "family": "Iridaceae",
        "native_region": "Eastern & Central North America (wetlands, marshes, stream banks)",
        "common_colours": ["Purple", "Blue-Violet", "Lavender", "Rare White"],
        "short_summary": (
            "A graceful wetland iris with balanced, medium-sized sepals and upright petals, famous for its "
            "variegated purple-blue veining and golden-yellow signal patch."
        ),
        "physical_characteristics": (
            "Grows 40–90 cm tall in damp meadows and shorelines. The arching sword-like leaves have a slight "
            "purplish tint at the base, supporting flowers with spreading falls and well-developed upright standards."
        ),
        "sepal_petal_differences": (
            "Both sepals and petals are clearly visible: upright inner petals (standards) reach roughly half to "
            "two-thirds the length of the drooping outer sepals (falls). The falls feature a crisp greenish-yellow "
            "throat patch surrounded by dark purple veins."
        ),
        "distinction_guide": (
            "Intermediate in petal size (petal length ~3.0–5.1 cm, petal width ~1.0–1.8 cm) between Iris setosa "
            "and Iris virginica. Compared with Iris virginica, its falls tend to have a sharper white-and-violet "
            "veined border around a smaller greenish-yellow signal rather than a bright fuzzy yellow crest."
        ),
        "interesting_facts": [
            "Iris versicolor is the official provincial flower of Quebec, Canada.",
            "Its species epithet 'versicolor' means 'variously coloured', referring to the shifting blue, violet, and yellow tones.",
            "In machine learning, its measurement region partially overlaps with Iris virginica, making it a classic test for non-linear boundaries.",
        ],
    },
    "virginica": {
        "key": "virginica",
        "display_name": "Iris Virginica",
        "scientific_name": "Iris virginica",
        "common_names": ["Virginia Iris", "Southern Blue Flag"],
        "family": "Iridaceae",
        "native_region": "Eastern & Southeastern United States (swamps, marshes, pond margins)",
        "common_colours": ["Violet", "Deep Blue", "Purple", "Occasional White"],
        "short_summary": (
            "The largest-flowered of the three classic species, recognized by long, broad petals and prominent "
            "velvety yellow-gold signal patches at the base of its falls."
        ),
        "physical_characteristics": (
            "A vigorous wetland perennial reaching 60–100 cm with bright green arching foliage. Produces large, "
            "showy blooms ranging from pale lavender-blue to deep royal violet."
        ),
        "sepal_petal_differences": (
            "Possesses the largest petals of the three species (petal length typically 4.5–6.9 cm, petal width "
            "1.4–2.5 cm). Its upright standards are broad and prominent, while the wide falls carry a vivid, "
            "slightly pubescent bright-yellow blotch."
        ),
        "distinction_guide": (
            "Separated from Iris setosa by much larger petals and from Iris versicolor by larger average petal "
            "length/width and a brighter, velvety yellow signal at the sepal base instead of a predominantly "
            "greenish-white veined throat."
        ),
        "interesting_facts": [
            "Together with Iris setosa and Iris versicolor, it forms one of the most famous trios in statistical pattern recognition.",
            "Pollination is primarily carried out by bumblebees guided by the bright yellow nectar guides on the falls.",
            "Closely related to Iris versicolor; botanists still study natural hybrid zones where their ranges meet.",
        ],
    },
}

FEATURE_BOUNDS = {
    "sepal_length": {"min": 2.0, "max": 12.0, "label": "Sepal Length (cm)", "unit": "cm"},
    "sepal_width": {"min": 1.0, "max": 8.0, "label": "Sepal Width (cm)", "unit": "cm"},
    "petal_length": {"min": 0.2, "max": 10.0, "label": "Petal Length (cm)", "unit": "cm"},
    "petal_width": {"min": 0.05, "max": 5.0, "label": "Petal Width (cm)", "unit": "cm"},
}

FLOWER_COLOURS = ["Purple", "Blue", "Violet", "White", "Yellow"]

CONFIDENCE_DISCLAIMER = (
    "Model confidence reflects calibrated statistical probability based on the training distribution—not a "
    "guarantee of botanical correctness. Overlapping morphology, lighting, camera angle, or cultivar variation "
    "can cause uncertainty or misclassification."
)
