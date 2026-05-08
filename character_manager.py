import os
import json
import re

class CharacterManager:
    """
    MANHWA CHARACTER BIBLE & IDENTITY RESOLUTION
    Prevents duplicates and maintains visual DNA across chapters.
    """
    def __init__(self, bible_path):
        self.bible_path = bible_path
        self.bible = {"series_title": "Unnamed", "characters": []}
        
        if os.path.exists(bible_path):
            with open(bible_path, 'r', encoding='utf-8') as f:
                self.bible = json.load(f)

    def resolve_identity(self, name_to_resolve):
        """Attempts to match a name/title to a canonical character ID."""
        n = name_to_resolve.lower()
        
        for char in self.bible["characters"]:
            # Check canonical name
            if n == char["canonical_name"].lower():
                return char
            # Check aliases
            if n in [a.lower() for a in char.get("aliases", [])]:
                return char
        
        return None

    def add_new_character(self, name, description="No specific details", role="Side Character", gender="neutral"):
        """
        AUTOMATION UPGRADE: Automatically picks a best-fit Visual Archetype from the library.
        """
        char_id = f"CHR_{len(self.bible['characters']) + 1:04d}"
        d = description.lower()
        
        # 🟢 1. Intelligent Gender & Role Archetype Logic
        visual_desc = "F_21" # Default: Simple Village Girl
        
        # Determine Gender
        is_female = any(x in d for x in ["she", "her", "lady", "girl", "woman", "empress", "villainess", "princess"])
        is_male = any(x in d for x in ["he", "him", "man", "prince", "duke", "lord", "butler", "knight"])
        
        if is_female:
            if "villainess" in d or "rival" in d: visual_desc = "F_17" # Arrogant Rival
            elif "empress" in d or "queen" in d: visual_desc = "F_05" # Empress
            elif "knight" in d or "warrior" in d: visual_desc = "F_02" # Female Knight
            elif "maid" in d or "servant" in d: visual_desc = "F_04" # Playful Maid
            elif "princess" in d or "noble" in d: visual_desc = "F_01" # Ice Princess
            else: visual_desc = f"F_{((len(self.bible['characters']) % 10) + 1):02d}" # Cycling 1-10
        elif is_male:
            if "prince" in d or "crown" in d: visual_desc = "M_05" # Crown Prince
            elif "butler" in d or "servant" in d or "guard" in d: visual_desc = "M_07" # Stoic Butler
            elif "duke" in d or "lord" in d: visual_desc = "M_01" # Cold Nobleman
            elif "knight" in d or "commander" in d: visual_desc = "M_19" # Knight Commander
            else: visual_desc = f"M_{((len(self.bible['characters']) % 10) + 1):02d}" # Cycling 1-10
            
        print(f"🧬 Autonomously Assigned Visual DNA: {visual_desc} for {name}")

        new_char = {
            "char_id": char_id,
            "canonical_name": name,
            "aliases": [name],
            "role": role,
            "gender": "female" if is_female else ("male" if is_male else gender),
            "visual_profile": {
                "description": visual_desc,
                "outfit_version": "default_v1"
            },
            "continuity": {"injuries": [], "mood": "neutral"}
        }
        
        self.bible["characters"].append(new_char)
        self.save_bible()
        return new_char

    def save_bible(self):
        with open(self.bible_path, 'w', encoding='utf-8') as f:
            json.dump(self.bible, f, indent=4, ensure_ascii=False)

    def get_prompt_dna(self, scene_text):
        """Returns the concatenated visual descriptions of all characters detected in a scene."""
        dna_string = ""
        scene_lower = scene_text.lower()
        
        # Load Global Library for base archetype lookup
        library_path = os.path.join(os.path.dirname(self.bible_path), "../../character_library.json")
        lib = {}
        if os.path.exists(library_path):
            with open(library_path, 'r') as lib_f:
                data = json.load(lib_f)
                lib = {**data.get("male_characters", {}), **data.get("female_characters", {})}

        detected_count = 0
        for char in self.bible["characters"]:
            is_present = False
            # Check name or aliases in the scene text
            if char["canonical_name"].lower() in scene_lower:
                is_present = True
            else:
                for alias in char.get("aliases", []):
                    if alias.lower() in scene_lower:
                        is_present = True
                        break
            
            if is_present:
                # Robustly handle both 'visual_profile' and 'visual_description' formats
                desc = ""
                if "visual_profile" in char and isinstance(char["visual_profile"], dict):
                    desc = char["visual_profile"].get("description", "")
                elif "visual_description" in char:
                    desc = char["visual_description"]
                elif "prompt_keywords" in char:
                    desc = ", ".join(char["prompt_keywords"])
                
                # Check if description is actually a Library ID (like M_01)
                if desc in lib:
                    desc = lib[desc]
                    
                if desc:
                    dna_string += f"{desc}, "
                    detected_count += 1
                
        # If too many characters, prioritize important roles or keep it brief
        return dna_string.strip(", ")

    def auto_discover_from_story(self, story_data, generator_callback=None):
        """
        AUTOMATION UPGRADE: scans scenes for names even if no characters list is provided.
        Now with 'Common Word Filtering' to prevent prompt pollution.
        """
        newly_discovered = []
        
        # 🟢 1. Hindi Stopwords (Blacklist) to prevent common words from becoming "characters"
        HINDI_STOPWORDS = {
            "कर", "गई", "गया", "था", "थी", "थे", "है", "हैं", "को", "का", "की", "के", "में", "पर", "से", "ने", "ही", 
            "भी", "और", "तो", "जो", "वह", "वे", "उस", "उन", "इस", "इन", "लिए", "दिया", "लिया", "हो", "रहे", "रही", 
            "रहा", "करके", "करना", "करने", "होने", "होना", "सब", "कोई", "कुछ", "बहुत", "कम", "ज्यादा", "लगभग", "सामने",
            "पहली", "दूंगी", "चिल्लाई", "सीखेगी", "बोला", "बोली", "कहा", "सुना", "देखा", "रूप", "वाला", "वाले", "वाली",
            "मुस्कान", "बाल", "आंखें", "खून", "हाथ", "पैर", "सिर", "शरीर", "कपड़े", "महल", "कमरा", "दरवाजा", "खिड़की",
            "दिन", "रात", "सुबह", "शाम", "वक्त", "समय", "अब", "तब", "जब", "कहाँ", "वहाँ", "यहाँ", "कैसे", "क्यों"
        }
        
        # 🟢 Format 1: Explicit Dictionary (High Confidence)
        if isinstance(story_data, dict):
            char_dict = story_data.get("characters", {})
            for name, value in char_dict.items():
                if name in HINDI_STOPWORDS: continue
                if not self.resolve_identity(name):
                    desc = value if isinstance(value, str) else name
                    char = self.add_new_character(name, description=desc)
                    newly_discovered.append(char)
                    
        # 🟢 Format 2: Implicit Scene Extraction
        scenes = story_data if isinstance(story_data, list) else story_data.get("scenes", [])
        
        # 🧪 SAFETY CHECK: If we already have primary characters, be extremely conservative
        is_populated = len([c for c in self.bible["characters"] if not str(c.get("id", c.get("char_id", ""))).startswith("CHR_")]) > 0
        
        detected_names = set()
        for s in scenes:
            text = s.get("hindi_text", "")
            # Only match words that appear in the English prompt too, or meet high length requirements
            words = re.findall(r'([अ-ह][अ-ह़ा-ौ्ँ-ः]{2,15})', text)
            for w in words:
                if w in HINDI_STOPWORDS: continue
                if len(w) < 3: continue # Skip very short words which are often noise
                
                # If populated, only add if the word is also seen in English or looks like a proper noun
                # For now, we'll just stop adding implicit characters if the bible is already established.
                if is_populated:
                    continue 
                    
                detected_names.add(w)
                
        # Only add names that appear with some frequency or in the image prompt if available
        for name in detected_names:
            if not self.resolve_identity(name):
                # Check if it's explicitly mentioned in any image_prompt (English)
                # This increases confidence that it's a character.
                is_significant = False
                context = ""
                for sc in scenes:
                    prompt = sc.get("image_prompt", "").lower()
                    if name in sc.get("hindi_text", ""):
                        context += prompt + " "
                        # If the name (translated or literal) appears in the English prompt, it's a character
                        # (Simple heuristic)
                        is_significant = True
                
                if is_significant:
                    char = self.add_new_character(name, description=context[:200])
                    newly_discovered.append(char)
                
        return len(self.bible["characters"])

    def generate_master_portrait(self, char, generator_callback):
        """Generates a permanent Master Reference Portrait for a character."""
        ref_dir = Path(self.bible_path).parent / "memory" / "face_refs"
        ref_dir.mkdir(parents=True, exist_ok=True)
        
        # 1. Generate Neutral Portrait
        print(f"   🖼️ Creating Master Portrait for {char['canonical_name']}...")
        ref_path = ref_dir / f"{char['char_id']}_master.png"
        
        # Use the generator callback to produce the image
        img_path = generator_callback(
            char["visual_profile"]["description"], 
            output_name=str(ref_path),
            technical_tags="flat color background, simple portrait, neutral expression, high-detail face"
        )
        
        # Update Bible with the new reference
        char["consistency_assets"] = {
            "master_portrait": str(ref_path),
            "approved_refs": [str(ref_path)]
        }
        self.save_bible()
        return str(ref_path)
