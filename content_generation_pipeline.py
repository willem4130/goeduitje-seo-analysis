#!/usr/bin/env python3
"""
GoedUitje Content Generation Pipeline
====================================

Generates 30 Facebook posts (posts 21-50) following the 8 content pillars strategy
with proper distribution percentages and brand voice alignment.

Author: AI Content Generator
Date: September 2025
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import random

class GoedUitjeContentGenerator:
    """Content generator for GoedUitje Facebook posts following brand strategy."""

    def __init__(self):
        """Initialize the content generator with strategy parameters."""
        self.content_pillars = {
            "Proef de wereld": {
                "focus": "Recepten, kookvaardigheden, kitchen hacks",
                "visual": "Groene achtergrond 'Proef de wereld'",
                "cta": "Volg voor meer world cooking + teamtips",
                "requirements": "Hook in 2 sec, 3-5 stappen, tekstoverlays, culturele bron benoemen"
            },
            "Kijkje in de keuken": {
                "focus": "Workshop highlights, cooking techniques",
                "visual": "Lichtblauwe achtergrond 'Kijkje in de keuken'",
                "cta": "Volg voor cases & formats",
                "requirements": "Praktische info (duur, groepsgrootte), learning outcomes"
            },
            "Stadsspel Snapshot": {
                "focus": "Team building activities, city games",
                "visual": "Blauwe achtergrond 'Stadsspel snapshot'",
                "cta": "Volg voor formats & prijsinfo",
                "requirements": "Duur, groepsgrootte, gebied, leerdoelen"
            },
            "Behind the Scenes": {
                "focus": "Business lessons, challenges, cultural insights",
                "visual": "Bruine achtergrond 'Binnen bij Goeduitje'",
                "cta": "Volg voor meer 'building in public'",
                "requirements": "Situatie → les → next step, concreet voorbeeld"
            },
            "Teamuitje Tip": {
                "focus": "Team strengthening tips, practical tools",
                "visual": "Rode achtergrond 'Teamuitje Tip'",
                "cta": "Volg voor meer organiser-tools",
                "requirements": "Toepasbaar (checklist, template), saves stimuleren"
            },
            "Door Onze Ogen": {
                "focus": "Cultural experiences, Dutch traditions, differences",
                "visual": "Roze achtergrond 'Door Onze Ogen'",
                "cta": "Volg voor meer world-bites",
                "requirements": "1 feit + 1 toepassing, waardig, geen stereotypering"
            },
            "Aankondigingen": {
                "focus": "New workshops, locations, events",
                "visual": "Roodpaarse achtergrond",
                "cta": "Boek nu je plek!",
                "requirements": "Datum, tijd, locatie, beschikbaarheid"
            },
            "Impressie boekingen": {
                "focus": "Workshop impressions, testimonials",
                "visual": "Zwarte achtergrond",
                "cta": "Book je volgende workshop!",
                "requirements": "Consent geregeld, authentieke ervaringen"
            }
        }

        # Distribution strategy for 30 posts
        self.distribution = {
            "Cultural Education": 8,  # 25% - Proef de wereld, Door Onze Ogen
            "Community Stories": 6,   # 20% - Impressie boekingen, testimonials
            "Behind-Scenes": 5,       # 15% - Behind the Scenes, business insights
            "Seasonal": 5,            # 15% - Holiday content, seasonal recipes
            "Expert Spotlights": 3,   # 10% - Kijkje in de keuken, chef stories
            "Team Building": 2,       # 5% - Stadsspel, Teamuitje tips
            "Announcements": 1        # 5% - Aankondigingen
        }

        self.brand_voice = {
            "tone": "Warm, authentic, inclusive, educational",
            "language": "Dutch with cultural terms explained",
            "emoji_usage": "Moderate, culturally relevant",
            "storytelling": "Personal stories, cultural connections",
            "community_focus": "Building bridges through food"
        }

        self.target_audiences = [
            "Corporate Teams (8-15 colleagues)",
            "Friend Groups (cultural food enthusiasts)",
            "Families (cultural learning experiences)",
            "Food Lovers (authentic Middle Eastern cuisine)"
        ]

        self.cultural_experts = {
            "Noura": {"origin": "Lebanon", "specialties": ["kibbeh", "hummus", "traditional Lebanese"]},
            "Amira": {"origin": "Morocco", "specialties": ["tagines", "khubz", "ras el hanout"]},
            "Zinab": {"origin": "Syria", "specialties": ["syrian desserts", "middle eastern sweets"]},
            "Mohammed": {"origin": "Egypt", "specialties": ["ful medames", "egyptian bread"]}
        }

    def generate_post_content(self, post_number: int, category: str, pillar: str) -> Dict:
        """Generate content for a specific post."""

        # Calculate post date (starting from post 21, continuing weekly)
        start_date = datetime(2026, 3, 5)  # Starting after existing 20 posts
        post_date = start_date + timedelta(weeks=post_number-21)

        post_templates = {
            "Cultural Education": [
                self._generate_cultural_education_post,
                self._generate_recipe_education_post,
                self._generate_cultural_tradition_post
            ],
            "Community Stories": [
                self._generate_testimonial_post,
                self._generate_success_story_post,
                self._generate_community_highlight_post
            ],
            "Behind-Scenes": [
                self._generate_business_insight_post,
                self._generate_preparation_post,
                self._generate_challenge_post
            ],
            "Seasonal": [
                self._generate_seasonal_recipe_post,
                self._generate_holiday_fusion_post,
                self._generate_seasonal_event_post
            ],
            "Expert Spotlights": [
                self._generate_chef_spotlight_post,
                self._generate_technique_post,
                self._generate_workshop_highlight_post
            ],
            "Team Building": [
                self._generate_team_tip_post,
                self._generate_stadsspel_post,
                self._generate_corporate_success_post
            ],
            "Announcements": [
                self._generate_workshop_announcement_post,
                self._generate_new_location_post,
                self._generate_special_event_post
            ]
        }

        # Select random template from category
        template_func = random.choice(post_templates[category])
        content = template_func(post_number, post_date)

        return {
            "post_number": post_number,
            "date": post_date.strftime("%d %B %Y"),
            "category": category,
            "pillar": pillar,
            "content": content,
            "visual_requirements": self.content_pillars[pillar]["visual"],
            "cta": self.content_pillars[pillar]["cta"],
            "requirements": self.content_pillars[pillar]["requirements"]
        }

    def _generate_cultural_education_post(self, post_num: int, date: datetime) -> str:
        """Generate cultural education content."""
        topics = [
            {
                "dish": "Za'atar",
                "origin": "Levant region",
                "facts": ["Bestaat uit 4 basis ingrediënten: sumak, tijm, sesam, zout",
                         "Elke familie heeft eigen recept",
                         "Wordt gegeten met olijfolie en brood"],
                "cultural_note": "In Palestina zeggen ze: 'Za'atar maakt je slim!'",
                "workshop_tie": "Leer je eigen za'atar blend maken in onze workshop!"
            },
            {
                "dish": "Oud kaas maken",
                "origin": "Middle Eastern tradition",
                "facts": ["Labneh is yogurt die 12 uur uitlekt",
                         "Wordt dikker dan Griekse yogurt",
                         "Perfect als dip of spread"],
                "cultural_note": "Amira's oma maakte elke week verse labneh",
                "workshop_tie": "Probeer het zelf in onze cheese-making workshop!"
            },
            {
                "dish": "Freekeh graan",
                "origin": "Ancient Syria",
                "facts": ["Jonge tarwe die geroosterd wordt",
                         "Meer eiwit dan rijst",
                         "Nootachtige smaak"],
                "cultural_note": "2000 jaar oud recept, nog steeds populair",
                "workshop_tie": "Ontdek freekeh in onze gezonde granen workshop!"
            }
        ]

        topic = random.choice(topics)

        return f"""🌍 Wist je dat {topic['dish']} uit {topic['origin']} komt?

Deze authentieke ingrediënt heeft een fascinerende geschiedenis! 📚

Interessante feiten:
✨ {topic['facts'][0]}
✨ {topic['facts'][1]}
✨ {topic['facts'][2]}

💡 Culturele wijsheid: {topic['cultural_note']}

{topic['workshop_tie']} 👨‍🍳

Welk Middle Eastern ingrediënt wil jij beter leren kennen? Reageer in de comments! 👇

#GoedUitje #MiddleEasternCuisine #CulturalEducation #Nijmegen"""

    def _generate_recipe_education_post(self, post_num: int, date: datetime) -> str:
        """Generate recipe education content."""
        recipes = [
            {
                "dish": "Perfect Hummus",
                "secret": "IJsblokjes tijdens mixen",
                "why": "Maakt de hummus extra romig",
                "steps": ["Kikkererwten 24h weken", "Kook met bakingsoda", "Mix met ijsblokjes", "Tahini langzaam toevoegen"],
                "expert": "Noura"
            },
            {
                "dish": "Fluffy Pita Brood",
                "secret": "Heel hoge oven temperatuur",
                "why": "Zorgt voor de perfecte pocket",
                "steps": ["Deeg 2 uur rijzen", "Oven op 250°C", "Snel bakken 3-4 min", "Meteen in handdoek"],
                "expert": "Amira"
            },
            {
                "dish": "Sappige Kofta",
                "secret": "Geraspte ui in het gehakt",
                "why": "Houdt het vlees sappig en mals",
                "steps": ["Ui fijn raspen", "Mengen met gehakt", "Kruiden toevoegen", "Rustig grillen"],
                "expert": "Mohammed"
            }
        ]

        recipe = random.choice(recipes)

        return f"""👨‍🍳 Het geheim van {recipe['dish']} volgens {recipe['expert']}!

🔍 **Chef's secret:** {recipe['secret']}
❓ **Waarom werkt dit?** {recipe['why']}

De stappen:
1️⃣ {recipe['steps'][0]}
2️⃣ {recipe['steps'][1]}
3️⃣ {recipe['steps'][2]}
4️⃣ {recipe['steps'][3]}

💪 Pro tip: Dit kleine detail maakt het verschil tussen 'goed' en 'restaurant-kwaliteit'!

Probeer je dit thuis? Laat ons weten hoe het ging! 📸

In onze workshops leer je alle chef's secrets van onze expert instructeurs! 🌟

#GoedUitje #ChefSecrets #MiddleEasternCooking #HomeCooking"""

    def _generate_cultural_tradition_post(self, post_num: int, date: datetime) -> str:
        """Generate cultural tradition content."""
        traditions = [
            {
                "tradition": "Iftar tradition",
                "description": "Het breken van de vasten bij zonsondergang",
                "elements": ["Beginnen met dadels en water", "Samen eten met familie", "Dankbaarheid uitspreken"],
                "modern": "Ook niet-moslims waarderen deze mindful eating approach",
                "lesson": "Bewust eten en samen zijn"
            },
            {
                "tradition": "Lebanese mezze culture",
                "description": "Kleine gerechten delen met grote groepen",
                "elements": ["Vele kleine schaaltjes", "Iedereen proeft alles", "Gesprekken tijdens eten"],
                "modern": "Perfect voor moderne borrelcultuur",
                "lesson": "Delen verbindt mensen"
            },
            {
                "tradition": "Moroccan tea ceremony",
                "description": "Thee zetten als gastvrijheidsritueel",
                "elements": ["Drie glazen thee drinken", "Verschillende smaken per glas", "Respect voor gasten"],
                "modern": "Mindfulness voor drukke tijden",
                "lesson": "Tijd nemen voor verbinding"
            }
        ]

        tradition = random.choice(traditions)

        return f"""🕌 Traditie Spotlight: {tradition['tradition']}

{tradition['description']} - een prachtige culturele praktijk die we kunnen leren! 💫

Traditionele elementen:
🔸 {tradition['elements'][0]}
🔸 {tradition['elements'][1]}
🔸 {tradition['elements'][2]}

🌍 **Moderne toepassing:** {tradition['modern']}

💡 **De wijsheid:** {tradition['lesson']}

In Nederland kunnen we deze mooie tradities omarmen en aanpassen aan ons leven. Het gaat om de intentie achter de handeling! ❤️

Heb jij wel eens een culturele traditie ervaren die je raakte? Deel je verhaal! 👇

#GoedUitje #CulturalTraditions #Mindfulness #Community"""

    def _generate_testimonial_post(self, post_num: int, date: datetime) -> str:
        """Generate testimonial/community story content."""
        testimonials = [
            {
                "name": "Linda van de Berg",
                "context": "Kwam met vriendinnengroep voor verjaardagsworkshop",
                "before": "Had nog nooit Middle Eastern gekookt",
                "after": "Organiseert nu zelf Lebanese avonden thuis",
                "quote": "GoedUitje heeft mijn keuken horizon verbreed. Mijn gasten zijn elke keer onder de indruk!",
                "impact": "Kookt nu wekelijks Middle Eastern gerechten"
            },
            {
                "name": "Team Radboud UMC",
                "context": "Teambuilding workshop voor 12 collega's",
                "before": "Kenden elkaar vooral van werk",
                "after": "Ontdekten elkaars persoonlijke verhalen",
                "quote": "We leerden niet alleen koken, maar ook over elkaars achtergronden. Onze samenwerking is echt verbeterd!",
                "impact": "Organiseren nu maandelijkse teamlunches"
            },
            {
                "name": "Familie Janssen",
                "context": "Workshop met tieners voor culturele educatie",
                "before": "Kinderen waren sceptisch over 'vreemd' eten",
                "after": "Nu experimenteren ze zelf met kruiden",
                "quote": "Mijn 15-jarige zoon vraagt nu om hummus in zijn lunchbox. Ongelooflijk!",
                "impact": "Hele familie eet nu gevarieerder"
            }
        ]

        testimonial = random.choice(testimonials)

        return f"""⭐ Verhaal van de week: {testimonial['name']}

{testimonial['context']} en wat een transformatie! 🌟

**Voor de workshop:** {testimonial['before']}
**Na de workshop:** {testimonial['after']}

💬 "{testimonial['quote']}"

🚀 **Het resultaat:** {testimonial['impact']}

Dit is waarom we doen wat we doen - voedsel brengt mensen samen en opent nieuwe werelden! 🌍❤️

Heb jij ook een GoedUitje verhaal? We horen het graag! Deel het in de comments of tag ons in je posts! 👇

#GoedUitje #CustomerStory #Transformation #Community #Nijmegen"""

    def _generate_success_story_post(self, post_num: int, date: datetime) -> str:
        """Generate success story content."""
        stories = [
            {
                "participant": "Mark",
                "journey": "Van keuken-angst naar confidence",
                "timeframe": "6 maanden, 4 workshops",
                "milestones": ["Eerste workshop: kon alleen pasta koken", "Tweede workshop: durfde te experimenteren", "Nu: kookt voor familie en vrienden"],
                "current_status": "Plant eigen Middle Eastern dinner party",
                "transformation": "Koken werd van stress naar passie"
            },
            {
                "participant": "Startup team Brightful",
                "journey": "Van stressvolle deadlines naar teamharmonie",
                "timeframe": "3 workshops over 4 maanden",
                "milestones": ["Werkten vaak langs elkaar heen", "Ontdekten gemeenschappelijke interesses", "Leerden elkaars culturele achtergronden"],
                "current_status": "Regelmatige team cooking sessions",
                "transformation": "Communicatie en vertrouwen drastisch verbeterd"
            }
        ]

        story = random.choice(stories)

        return f"""🎯 Success Story: {story['participant']}

Een prachtige reis van {story['journey']} in {story['timeframe']}! 📈

**De mijlpalen:**
✅ {story['milestones'][0]}
✅ {story['milestones'][1]}
✅ {story['milestones'][2]}

🌟 **Waar staan ze nu:** {story['current_status']}

💫 **De transformatie:** {story['transformation']}

Voedsel heeft de kracht om levens te veranderen. Niet alleen wat we eten, maar hoe we ons verhouden tot koken, cultuur en elkaar! 🤝

Ben jij toe aan jouw eigen food transformation? Onze volgende workshop staat open voor nieuwe verhalen! 🚀

Welke kookuitdaging wil jij aangaan? Deel het met ons! 👇

#GoedUitje #SuccessStory #Transformation #Confidence #Community"""

    def _generate_community_highlight_post(self, post_num: int, date: datetime) -> str:
        """Generate community highlight content."""
        highlights = [
            {
                "event": "Community Potluck Avond",
                "participants": "25 GoedUitje alumni",
                "dishes": "12 verschillende Middle Eastern gerechten",
                "special_moment": "Noura en Amira kookten samen live",
                "connections": "Nieuwe vriendschappen ontstaan",
                "learning": "Recepten uitgewisseld tussen deelnemers"
            },
            {
                "event": "Kids Cultural Cooking Day",
                "participants": "8 families met kinderen 6-12 jaar",
                "dishes": "Kindvriendelijke Middle Eastern snacks",
                "special_moment": "6-jarige Emma leerde haar oma hummus maken",
                "connections": "Interculturale kindervriendschappen",
                "learning": "Ouders leerden van elkaar"
            }
        ]

        highlight = random.choice(highlights)

        return f"""🎉 Community Highlight: {highlight['event']}

Wat een magische avond! {highlight['participants']} kwamen samen voor {highlight['dishes']} 🍽️

**Het hoogtepunt:** {highlight['special_moment']} ✨

**Mooie momenten:**
👥 {highlight['connections']}
📚 {highlight['learning']}

Dit is wat community betekent - samen leren, delen en groeien door de universele taal van voedsel! 🌍❤️

Onze GoedUitje familie wordt elke dag sterker. Iedereen die ooit een workshop heeft gevolgd, hoort erbij! 🤗

Mis je onze community events? Volg ons voor updates over speciale bijeenkomsten!

Tag een GoedUitje vriend die dit zou waarderen! 👇

#GoedUitje #Community #Together #MiddleEasternFood #Nijmegen"""

    def _generate_business_insight_post(self, post_num: int, date: datetime) -> str:
        """Generate behind-scenes business insight content."""
        insights = [
            {
                "topic": "Locatie uitdagingen",
                "situation": "Zoeken naar keuken met open vuur mogelijkheden",
                "challenge": "Veel locaties hebben alleen elektrische kookplaten",
                "solution": "Netwerk opgebouwd van vuur-vriendelijke locaties",
                "lesson": "Flexibiliteit in menu planning is essentieel",
                "next_step": "Investeren in portable gas units voor meer vrijheid"
            },
            {
                "topic": "Werken met statushouders",
                "situation": "Complexe regelgeving rond uitkeringen en werken",
                "challenge": "Mensen willen werken maar zijn bang uitkering te verliezen",
                "solution": "Samenwerking met Nederlands de Baas voor duidelijkheid",
                "lesson": "Goede begeleiding en communicatie is cruciaal",
                "next_step": "Meer structurele partnerships met inburgeringorganisaties"
            },
            {
                "topic": "Kruiden balancing act",
                "situation": "Verschillende ervaringsniveaus in workshops",
                "challenge": "Beginnende koks vs ervaren experimenteerders",
                "solution": "Basis recept + 'adventure level' opties",
                "lesson": "Inclusief design werkt voor alle niveaus",
                "next_step": "Persoonlijke kruidenmix stations ontwikkelen"
            }
        ]

        insight = random.choice(insights)

        return f"""🏗️ Behind the Scenes: {insight['topic']}

**De situatie:** {insight['situation']} 🤔

**Uitdaging:** {insight['challenge']}

**Onze oplossing:** {insight['solution']} ✅

💡 **Wat we leerden:** {insight['lesson']}

🎯 **Volgende stap:** {insight['next_step']}

Building in public betekent ook de struggles delen. Elke uitdaging maakt ons beter in wat we doen! 💪

Ondernemers in de zaal - herken je dit? Hoe los jij dit soort uitdagingen op?

Laat het ons weten in de comments! 👇

#GoedUitje #BuildingInPublic #Entrepreneurship #Lessons #Growth"""

    def _generate_preparation_post(self, post_num: int, date: datetime) -> str:
        """Generate preparation behind-scenes content."""

        return f"""🎬 Behind the Scenes: 48 uur voor workshop dag

Jullie zien de magische 3 uur workshop, maar kijk eens wat er allemaal gebeurt vooraf! 👀

**2 dagen voor:**
🛒 Boodschappen bij onze trusted Middle Eastern suppliers
📋 Menu final check met instructeurs
🥄 Spice blends voorbereiden

**1 dag voor:**
🌿 Verse kruiden sorteren en wassen
🥖 Broden bakken voor authentieke smaak
📦 Alle materialen checken en inpakken

**Workshop dag:**
⏰ 3 uur voor start: Locatie setup
🔥 2 uur voor start: Kookstations voorbereiden
👨‍🍳 1 uur voor start: Chef briefing en finale check

**Het resultaat:** Jullie kunnen meteen beginnen met leren en genieten! ✨

Quality heeft geen shortcuts. Elke workshop moet perfect zijn! 💯

Waardeer je deze aandacht voor detail? Laat het ons weten! ❤️

#GoedUitje #BehindTheScenes #Quality #Preparation #AttentionToDetail"""

    def _generate_challenge_post(self, post_num: int, date: datetime) -> str:
        """Generate challenge/learning content."""
        challenges = [
            {
                "challenge": "Authentiek blijven vs toegankelijk maken",
                "context": "Nederlandse gasten vs traditionele recepten",
                "approach": "Basis authentiek houden, opties voor aanpassingen",
                "learning": "Cultuur delen betekent ook uitleggen waarom",
                "success": "Mensen waarderen de verhalen achter gerechten"
            },
            {
                "challenge": "Taalbarrières overbruggen",
                "context": "Instructeurs met verschillende taalniveaus",
                "approach": "Visual cooking methods en vertaal-buddy systeem",
                "learning": "Koken is een universele taal",
                "success": "Deelnemers leren ook woorden in andere talen"
            }
        ]

        challenge = random.choice(challenges)

        return f"""💪 Uitdaging & Groei: {challenge['challenge']}

**De situatie:** {challenge['context']}

**Onze aanpak:** {challenge['approach']} 🎯

**Wat we ontdekten:** {challenge['learning']} 💡

**Het succes:** {challenge['success']} ✨

Elke uitdaging is een kans om beter te worden. We leren net zoveel van onze deelnemers als zij van ons! 🤝

Deze obstacles maken ons sterker en creatiever in hoe we culturen verbinden door voedsel.

Welke uitdagingen heb jij overwonnen die je sterker maakten? Inspireer ons! 👇

#GoedUitje #Growth #Challenges #Learning #CulturalBridge"""

    def _generate_seasonal_recipe_post(self, post_num: int, date: datetime) -> str:
        """Generate seasonal recipe content."""

        # Determine season based on date
        month = date.month
        if month in [3, 4, 5]:
            season = "lente"
            seasonal_posts = [
                {
                    "dish": "Fattoush salade met lente groenten",
                    "season_ingredient": "verse radijsjes en jonge sla",
                    "cultural_tie": "Traditie van verse kruiden na winter",
                    "health_benefit": "Vol vitamines na donkere maanden",
                    "workshop_tie": "Lente Fresh workshop in april"
                }
            ]
        elif month in [6, 7, 8]:
            season = "zomer"
            seasonal_posts = [
                {
                    "dish": "Koude mezze platter",
                    "season_ingredient": "tomaten en komkommers op temperatuur",
                    "cultural_tie": "Hete zomers in Midden-Oosten",
                    "health_benefit": "Verkoelend en hydraterend",
                    "workshop_tie": "Zomer BBQ Middle Eastern style"
                }
            ]
        elif month in [9, 10, 11]:
            season = "herfst"
            seasonal_posts = [
                {
                    "dish": "Roasted pompoen met za'atar",
                    "season_ingredient": "Nederlandse pompoen met Middle Eastern twist",
                    "cultural_tie": "Pompoenen zijn ook populair in Libanon",
                    "health_benefit": "Beta-caroteen boost voor immuniteit",
                    "workshop_tie": "Herfst Fusion workshop in november"
                }
            ]
        else:
            season = "winter"
            seasonal_posts = [
                {
                    "dish": "Warming harira soep",
                    "season_ingredient": "Winter comfort in een kom",
                    "cultural_tie": "Marokkaanse traditie voor koude dagen",
                    "health_benefit": "Verwarmende kruiden zoals gember",
                    "workshop_tie": "Winter Warmth workshop in januari"
                }
            ]

        post = random.choice(seasonal_posts)

        return f"""🍂 {season.title()} Special: {post['dish']}

Perfect voor dit weer - {post['season_ingredient']}! 🌡️

**Culturele connectie:** {post['cultural_tie']} 🌍

**Waarom nu perfect:** {post['health_benefit']} 💪

**Seizoen tip:** Gebruik Nederlandse {season} producten met Middle Eastern technieken voor het beste van beide werelden! 🤝

Gepland: {post['workshop_tie']} - save the date! 📅

Wat is jouw favoriete {season} gerecht om te maken? Deel je go-to comfort food! 👇

#GoedUitje #Seasonal #MiddleEasternFusion #LocalProduce #{season.title()}Cooking"""

    def _generate_holiday_fusion_post(self, post_num: int, date: datetime) -> str:
        """Generate holiday fusion content."""
        holidays = [
            {
                "holiday": "Pasen",
                "fusion": "Middle Eastern twist op Paas brunch",
                "dishes": ["Shakshuka met verse kruiden", "Za'atar bread", "Rose water fruit salad"],
                "cultural_bridge": "Lente vieringen bestaan in alle culturen",
                "family_appeal": "Perfect voor extended familie gatherings"
            },
            {
                "holiday": "Koningsdag",
                "fusion": "Oranje themed Middle Eastern party food",
                "dishes": ["Carrot hummus", "Oranje kruidenmix", "Saffron rice balls"],
                "cultural_bridge": "Samen vieren in diverse gemeenschap",
                "family_appeal": "Picknick vriendelijk en anders dan gewoon"
            },
            {
                "holiday": "Sinterklaas",
                "fusion": "Warme kruiden uit Midden-Oosten",
                "dishes": ["Kaneel baklava", "Cardamom cookies", "Warming spiced tea"],
                "cultural_bridge": "Kruiden als geschenk traditie",
                "family_appeal": "Internationale Sint ervaring"
            }
        ]

        holiday = random.choice(holidays)

        return f"""🎉 {holiday['holiday']} Fusion Idea: {holiday['fusion']}

Wie zegt dat Nederlandse feestdagen alleen Nederlandse gerechten moeten hebben? 🇳🇱🌍

**Ons fusion menu:**
🧡 {holiday['dishes'][0]}
🧡 {holiday['dishes'][1]}
🧡 {holiday['dishes'][2]}

**Waarom dit werkt:** {holiday['cultural_bridge']} ❤️

**Perfect voor:** {holiday['family_appeal']} 👨‍👩‍👧‍👦

Nederland wordt mooier als we tradities delen en mengen. {holiday['holiday']} met een internationaal tintje - dat is het nieuwe Nederland! 🌈

Ga jij dit proberen tijdens {holiday['holiday']}? Tag ons in je fusion experimenten! 📸

#GoedUitje #{holiday['holiday']}Fusion #CulturalMixing #ModernTraditions #Netherlands"""

    def _generate_seasonal_event_post(self, post_num: int, date: datetime) -> str:
        """Generate seasonal event content."""

        month = date.month
        if month in [3, 4, 5]:
            season_events = [
                {
                    "event": "Lente Awakening Workshop",
                    "theme": "Fresh herbs en nieuwe begin",
                    "special": "Garden-to-table cooking",
                    "timing": "Perfect voor lente energie"
                }
            ]
        elif month in [6, 7, 8]:
            season_events = [
                {
                    "event": "Zomer Sunset Cooking",
                    "theme": "Outdoor Middle Eastern BBQ",
                    "special": "Cooking onder sterren",
                    "timing": "Lange zomeravonden benutten"
                }
            ]
        elif month in [9, 10, 11]:
            season_events = [
                {
                    "event": "Herfst Harvest Festival",
                    "theme": "Seasonal produce meets ancient recipes",
                    "special": "Local ingredients, traditional methods",
                    "timing": "Oogst seizoen vieren"
                }
            ]
        else:
            season_events = [
                {
                    "event": "Winter Warmth Workshop",
                    "theme": "Comfort food from warm climates",
                    "special": "Hearty soups en warming spices",
                    "timing": "Koude dagen opwarmen"
                }
            ]

        event = random.choice(season_events)

        return f"""🌟 Special Event: {event['event']}

{event['theme']} - {event['timing']}! 🎯

**Wat maakt dit speciaal:**
✨ {event['special']}
✨ Seasonal menu aangepast aan het weer
✨ Limited edition workshop
✨ Extra focus op seizoen ingrediënten

Deze workshops zijn altijd snel uitverkocht omdat we echt inspelen op het seizoen en wat je lichaam nodig heeft! 💚

📅 Data komen binnenkort online
🎫 Early bird korting voor onze community
👥 Beperkt aantal plekken

Interesse? Reageer met 🙋‍♀️ of 🙋‍♂️ dan houden we je op de hoogte!

#GoedUitje #SeasonalWorkshop #LimitedEdition #Community #SpecialEvent"""

    def _generate_chef_spotlight_post(self, post_num: int, date: datetime) -> str:
        """Generate chef spotlight content."""
        chef_data = random.choice(list(self.cultural_experts.items()))
        chef_name = chef_data[0]
        chef_info = chef_data[1]

        chef_stories = {
            "Noura": {
                "background": "Opgegroeid in Beirut, grootgebracht door oma die elke dag verse kibbeh maakte",
                "specialty_story": "Leerde traditionele Lebanese kooktechnieken van kindsbeen af",
                "journey_nl": "5 jaar in Nederland, mist vooral de verse kruiden van thuis",
                "teaching_style": "Geduldig en storytelling - elk gerecht heeft een verhaal",
                "popular_dish": "Haar hummus recept is familie geheim van 3 generaties",
                "personal_touch": "Zingt vaak Arabische liedjes tijdens koken"
            },
            "Amira": {
                "background": "Casablanca roots, leerde koken in de medina van haar moeder",
                "specialty_story": "Expert in traditionele tagine cooking en ras el hanout blends",
                "journey_nl": "3 jaar in Nederland, houdt van Nederlandse directheid",
                "teaching_style": "Hands-on approach, laat iedereen proeven en aanpassen",
                "popular_dish": "Maakt de beste zelfgemaakte khubz (Marokkaans brood)",
                "personal_touch": "Deelt altijd verhalen over Marokkaanse familietradities"
            },
            "Zinab": {
                "background": "Damascus heritage, specializes in Syrian desserts en sweets",
                "specialty_story": "Leerde complexe dessert making van professionele banketbakkers",
                "journey_nl": "4 jaar in Nederland, waardeert de multiculturele samenleving",
                "teaching_style": "Precisie en perfectie - desserts vereisen exactheid",
                "popular_dish": "Haar ma'amoul cookies zijn legendary onder deelnemers",
                "personal_touch": "Gebruikt altijd verse rozenblaadjes in haar desserts"
            },
            "Mohammed": {
                "background": "Alexandrië opvoeding, master van Egyptian street food classics",
                "specialty_story": "Leerde authentic ful medames van straatverkopers",
                "journey_nl": "2 jaar in Nederland, fascinated door Dutch food culture",
                "teaching_style": "Energetic en interactive, houdt van kook competitions",
                "popular_dish": "Zijn Egyptian bread technique is workshop favoriet",
                "personal_touch": "Elke workshop begint met Egyptian welkomst ritueel"
            }
        }

        story = chef_stories[chef_name]

        return f"""👨‍🍳 Chef Spotlight: Meet {chef_name}!

{story['background']} 🌍

**Expertise:** {story['specialty_story']}

**Nederland journey:** {story['journey_nl']} 🇳🇱

**Teaching stijl:** {story['teaching_style']} 📚

**Signature dish:** {story['popular_dish']} ⭐

**Persoonlijke touch:** {story['personal_touch']} ❤️

{chef_name} brengt niet alleen authentieke recepten, maar ook de warmte en tradities van {chef_info['origin']} naar onze Nederlandse keuken!

Volgende workshop met {chef_name}: Binnenkort aangekondigd!

Welke {chef_info['origin']} gerecht wil jij leren van {chef_name}? Laat het ons weten! 👇

#GoedUitje #ChefSpotlight #{chef_name} #{chef_info['origin']}Cuisine #CulturalHeritage"""

    def _generate_technique_post(self, post_num: int, date: datetime) -> str:
        """Generate cooking technique content."""
        techniques = [
            {
                "technique": "Perfect Phyllo Handling",
                "difficulty": "Advanced",
                "why_hard": "Phyllo droogt uit binnen minuten",
                "secret": "Vochtige handdoek én olijfolie spray",
                "steps": ["Handdoek over unused sheets", "Spray elke laag licht", "Werk snel maar rustig", "Nooit perfectie verwachten"],
                "chef_tip": "Noura: 'Imperfect is authentic - echte baklava is nooit perfect'",
                "common_mistake": "Te veel olie gebruiken - wordt soggy"
            },
            {
                "technique": "Spice Bloom Technique",
                "difficulty": "Beginner",
                "why_hard": "Timing is alles - verbrand snel",
                "secret": "Koude pan start, medium heat max",
                "steps": ["Droge pan, koude start", "Kruiden toevoegen voor heat", "Geuren vrijkomen = klaar", "Onmiddellijk van vuur"],
                "chef_tip": "Amira: 'Je neus vertelt je wanneer - vertrouw je zintuigen'",
                "common_mistake": "Te hoge temperatuur - bittere smaak"
            },
            {
                "technique": "Perfect Rice Texture",
                "difficulty": "Intermediate",
                "why_hard": "Balans tussen fluffy en sticky",
                "secret": "Absorption method met steam finish",
                "steps": ["Spoelen tot water helder", "1:1.5 ratio rijst:water", "Kook tot bubbels stoppen", "20 min stomen op laag vuur"],
                "chef_tip": "Mohammed: 'Laatste 20 min nooit deksel optillen - patience!'",
                "common_mistake": "Te vaak roeren tijdens koken"
            }
        ]

        technique = random.choice(techniques)

        return f"""🎯 Master Class: {technique['technique']}

**Level:** {technique['difficulty']} 📊

**Waarom lastig:** {technique['why_hard']} 🤔

**Het geheim:** {technique['secret']} ✨

**Stap voor stap:**
1️⃣ {technique['steps'][0]}
2️⃣ {technique['steps'][1]}
3️⃣ {technique['steps'][2]}
4️⃣ {technique['steps'][3]}

👨‍🍳 **Chef wisdom:** {technique['chef_tip']}

❌ **Vermijd:** {technique['common_mistake']}

In onze workshops krijg je hands-on guidance bij dit soort technieken. Theory is leuk, maar practice makes perfect! 💪

Ga je dit proberen? Share je result met #GoedUitjeChallenge! 📸

#GoedUitje #CookingTechnique #MasterClass #SkillBuilding #MiddleEasternCooking"""

    def _generate_workshop_highlight_post(self, post_num: int, date: datetime) -> str:
        """Generate workshop highlight content."""
        workshops = [
            {
                "name": "Lebanese Comfort Food",
                "duration": "3.5 uur intensief",
                "group_size": "8 deelnemers",
                "menu": ["Kibbeh maken from scratch", "Tabouleh met perfecte peterselie cut", "Labneh cheese making", "Lebanese coffee ritual"],
                "learning_outcomes": ["Bulgur techniques", "Knife skills voor herbs", "Fermentation basics"],
                "special_element": "Noura deelt familie verhalen bij elk gerecht",
                "take_home": "Recipes + zelfgemaakte labneh + kruidenmix"
            },
            {
                "name": "Moroccan Spice Journey",
                "duration": "4 uur vol experience",
                "group_size": "10 deelnemers max",
                "menu": ["Tagine slow cooking", "Ras el hanout blending", "Preserved lemon making", "Mint tea ceremony"],
                "learning_outcomes": ["Spice balancing", "Slow cooking patience", "Preservation techniques"],
                "special_element": "Amira's spice market stories tijdens blending",
                "take_home": "Personal spice blend + preserved lemons + tagine tips"
            }
        ]

        workshop = random.choice(workshops)

        return f"""🎓 Workshop Highlight: {workshop['name']}

{workshop['duration']} van pure culturele immersion! ⏰

**Groepsgrootte:** {workshop['group_size']} - intimate setting voor persoonlijke aandacht 👥

**Wat je maakt:**
🍽️ {workshop['menu'][0]}
🍽️ {workshop['menu'][1]}
🍽️ {workshop['menu'][2]}
🍽️ {workshop['menu'][3]}

**Wat je leert:**
✅ {workshop['learning_outcomes'][0]}
✅ {workshop['learning_outcomes'][1]}
✅ {workshop['learning_outcomes'][2]}

**Special touch:** {workshop['special_element']} ❤️

**Mee naar huis:** {workshop['take_home']} 🎁

Deze workshop boekt altijd vol omdat je niet alleen kookt, maar een hele culturele reis meemaakt! 🌍

Interesse? DM ons voor beschikbare data!

#GoedUitje #WorkshopHighlight #{workshop['name'].replace(' ', '')} #CulturalImmersion"""

    def _generate_team_tip_post(self, post_num: int, date: datetime) -> str:
        """Generate team building tip content."""
        tips = [
            {
                "tip_title": "De 'Proef & Gok' Methode",
                "problem": "Teamleden durven geen feedback te geven",
                "solution": "Blind taste test van elkaars creaties",
                "how_it_works": ["Iedereen maakt hetzelfde gerecht", "Blind proeven zonder weten wie wat maakte", "Constructieve feedback in positieve setting"],
                "why_effective": "Haalt persoonlijke gevoelens weg uit feedback",
                "team_result": "Eerlijke communicatie in veilige omgeving",
                "transferable": "Meeting feedback, project reviews"
            },
            {
                "tip_title": "Kruidenstation Rotatie",
                "problem": "Sommige teamleden nemen teveel ruimte in",
                "solution": "Structured ingredient sharing system",
                "how_it_works": ["Elk station heeft andere kruiden", "Teams moeten onderhandelen en delen", "Samenwerking vereist voor volledig gerecht"],
                "why_effective": "Natuurlijke interdependentie creëert",
                "team_result": "Betere samenwerking en resource sharing",
                "transferable": "Project resources, expertise sharing"
            },
            {
                "tip_title": "Cultural Story Circle",
                "problem": "Team kent elkaars achtergronden niet",
                "solution": "Verhaal delen tijdens gerecht bereiden",
                "how_it_works": ["Elk teamlid deelt kultureel food memory", "Verbindt persoonlijke verhaal aan gerecht", "Active listening tijdens koken"],
                "why_effective": "Persoonlijke connectie in casual setting",
                "team_result": "Dieper begrip en empathie",
                "transferable": "Team retrospectives, onboarding"
            }
        ]

        tip = random.choice(tips)

        return f"""🏆 Teamhack van de Week: {tip['tip_title']}

**Het probleem:** {tip['problem']} 😕

**Onze oplossing:** {tip['solution']} 💡

**Hoe het werkt:**
1️⃣ {tip['how_it_works'][0]}
2️⃣ {tip['how_it_works'][1]}
3️⃣ {tip['how_it_works'][2]}

**Waarom zo effectief:** {tip['why_effective']} ✨

**Resultaat voor teams:** {tip['team_result']} 🎯

**Ook toepasbaar bij:** {tip['transferable']} 🔄

Deze technique gebruiken we standaard in onze teambuilding workshops omdat het zo goed werkt!

Wil je deze method uitproberen met je team? We kunnen een workshop op maat maken!

**Kopieer & plak dit in je team chat! 📋**

#GoedUitje #TeamHack #Teambuilding #Leadership #WorkshopTips"""

    def _generate_stadsspel_post(self, post_num: int, date: datetime) -> str:
        """Generate city game content."""
        games = [
            {
                "game_name": "Culinary Treasure Hunt Nijmegen",
                "theme": "Middle Eastern ingredients in Nederlandse context",
                "duration": "2.5 uur inclusief koken",
                "team_size": "4-6 personen per team",
                "challenges": ["Zoek halal slager met beste lamb", "Vind Turkish market met verse mint", "Local shop met tahini challenge"],
                "learning_goals": ["City navigation skills", "Cultural bridge building", "Resource finding creativity"],
                "end_goal": "Alle ingredients voor shared dinner",
                "team_building": "Samenwerking onder tijdsdruk in onbekende omgeving"
            },
            {
                "game_name": "Nijmegen Food Story Hunt",
                "theme": "Ontdek verhalen achter international food shops",
                "duration": "3 uur cultural immersion",
                "team_size": "3-5 personen per team",
                "challenges": ["Interview shop owner over food history", "Taste test challenge bij 3 shops", "Find secret ingredient lokale market"],
                "learning_goals": ["Communication skills", "Cultural curiosity", "Community connection"],
                "end_goal": "Presentation over ontdekte food stories",
                "team_building": "Samen onbekende gesprekken aangaan"
            }
        ]

        game = random.choice(games)

        return f"""🗺️ Stadsspel Spotlight: {game['game_name']}

{game['theme']} door het hart van Nijmegen! 🏃‍♀️🏃‍♂️

**Format:** {game['duration']} | **Teams:** {game['team_size']} 👥

**De challenges:**
🎯 {game['challenges'][0]}
🎯 {game['challenges'][1]}
🎯 {game['challenges'][2]}

**Wat teams leren:**
✅ {game['learning_goals'][0]}
✅ {game['learning_goals'][1]}
✅ {game['learning_goals'][2]}

**Het eindspel:** {game['end_goal']} 🏆

**Team building magic:** {game['team_building']} 🤝

Dit is veel meer dan een stadsspel - het is cultural exploration met je collega's! Je ontdekt niet alleen Nijmegen, maar ook elkaars problem-solving skills.

Planning een uniek teamuitje? Dit kan! DM voor beschikbaarheid! 📅

#GoedUitje #Stadsspel #TeamBuilding #Nijmegen #CulturalExploration"""

    def _generate_corporate_success_post(self, post_num: int, date: datetime) -> str:
        """Generate corporate team success content."""
        companies = [
            {
                "company": "TechStart Innovate",
                "team_size": "12 developers",
                "challenge": "Remote team meeting for first time IRL",
                "workshop_choice": "Lebanese cooking + stadsspel combo",
                "breakthrough_moment": "Quiet dev started sharing stories during kibbeh making",
                "business_impact": "Communication in standups improved dramatically",
                "follow_up": "Organised monthly team cooking sessions",
                "quote": "We finally feel like a real team, not just Slack names"
            },
            {
                "company": "Healthcare Plus",
                "team_size": "15 nurses & doctors",
                "challenge": "High stress environment, burnout prevention",
                "workshop_choice": "Relaxing Moroccan tagine workshop",
                "breakthrough_moment": "Shared stress relief techniques tijdens slow cooking",
                "business_impact": "Self-care initiatives started by team",
                "follow_up": "Quarterly stress-relief cooking sessions",
                "quote": "Taking time to create something beautiful together healed our team"
            }
        ]

        company = random.choice(companies)

        return f"""🏢 Corporate Success: {company['company']}

{company['team_size']} kwamen naar ons met deze uitdaging: {company['challenge']} 🎯

**Hun keuze:** {company['workshop_choice']}

**Het breakthrough moment:** {company['breakthrough_moment']} ✨

**Business impact:** {company['business_impact']} 📈

**Wat ze nu doen:** {company['follow_up']} 🔄

💬 **Team feedback:** "{company['quote']}"

Dit is waarom we teambuilding anders doen. Niet alleen fun activities, maar echte human connection die terug te vinden is op de werkvloer! 🤝

Heeft jouw team ook een uitdaging die creative teambuilding kan oplossen? Let's talk!

DM ons voor maatwerk teambuilding solutions! 💬

#GoedUitje #CorporateTeamBuilding #BusinessImpact #TeamTransformation #RealResults"""

    def _generate_workshop_announcement_post(self, post_num: int, date: datetime) -> str:
        """Generate workshop announcement content."""

        # Calculate workshop date (2-3 weeks from post date)
        workshop_date = date + timedelta(weeks=2)

        workshops = [
            {
                "name": "Syrian Dessert Masterclass",
                "chef": "Zinab",
                "specialty": "Ma'amoul & Baklava techniques",
                "duration": "4 uur sweet immersion",
                "what_included": ["3 verschillende dessert types", "Rozenblaadjes & pistaches", "Syrian coffee ceremony", "Take-home dessert box"],
                "max_participants": "8 personen",
                "special_note": "Perfecte date-night activity",
                "price_hint": "Early bird tot volgende week"
            },
            {
                "name": "Turkish Breakfast Workshop",
                "chef": "Noura met Turkish specialist",
                "specialty": "Authentic Turkish kahvaltı",
                "duration": "3 uur morning experience",
                "what_included": ["Zelfgemaakt Turkish bread", "Cheese making workshop", "Traditional preserves", "Turkish tea masterclass"],
                "max_participants": "10 personen",
                "special_note": "Weekendje-weg feeling in Nijmegen",
                "price_hint": "Groepskorting beschikbaar"
            }
        ]

        workshop = random.choice(workshops)

        return f"""📅 NIEUW: {workshop['name']} | {workshop_date.strftime('%d %B')}

{workshop['chef']} neemt je mee in {workshop['specialty']}! 👨‍🍳

**Programma:** {workshop['duration']} ⏰

**Je gaat maken:**
✨ {workshop['what_included'][0]}
✨ {workshop['what_included'][1]}
✨ {workshop['what_included'][2]}
✨ {workshop['what_included'][3]}

**Groepsgrootte:** {workshop['max_participants']} voor persoonlijke aandacht 👥

**Perfect voor:** {workshop['special_note']} 💕

**Bonus:** {workshop['price_hint']} 🎯

Deze workshop staat nog niet op onze website - exclusieve first access voor onze Facebook community! 🌟

**Interesse? Reageer met 🙋‍♀️ of 🙋‍♂️**
We sturen je dan de booking details direct!

Plekken zijn beperkt en onze announcements gaan altijd snel! ⚡

#GoedUitje #NewWorkshop #{workshop['name'].replace(' ', '')} #ExclusiveAccess #BookNow"""

    def _generate_new_location_post(self, post_num: int, date: datetime) -> str:
        """Generate new location announcement content."""
        locations = [
            {
                "city": "Arnhem",
                "venue": "Community Kitchen De Huiskamer",
                "special_feature": "Industrial style keuken met open fire cooking",
                "capacity": "tot 16 personen",
                "travel_benefit": "Dichtbij centraal station",
                "local_tie": "Samenwerking met Arnhemse multiculturele vereniging",
                "first_workshop": "Marokkaanse tagine workshop"
            },
            {
                "city": "Oss",
                "venue": "Kookstudio Samen",
                "special_feature": "Family-style dining area voor grote groepen",
                "capacity": "tot 20 personen",
                "travel_benefit": "Gratis parking beschikbaar",
                "local_tie": "Partnership met lokale Middle Eastern food shop",
                "first_workshop": "Lebanese family feast workshop"
            }
        ]

        location = random.choice(locations)

        return f"""🗺️ UITBREIDING: GoedUitje komt naar {location['city']}!

We openen onze tweede locatie in {location['venue']}! 🎉

**Wat maakt deze locatie speciaal:**
✨ {location['special_feature']}
✨ {location['capacity']} mogelijk
✨ {location['travel_benefit']}
✨ {location['local_tie']}

**Eerste workshop:** {location['first_workshop']} - datum volgt binnenkort! 📅

Voor onze {location['city']} vrienden: eindelijk dichtbij huis! Voor Nijmegenaars: road trip naar nieuwe keuken adventure! 🚗

Deze uitbreiding is mogelijk door jullie steun en enthousiasme. Onze GoedUitje familie groeit! ❤️

**{location['city']} locals:** Tag je vrienden die dit moeten weten!
**Nijmegen crew:** Wie gaat mee naar onze {location['city']} adventure? 👇

#GoedUitje #NewLocation #{location['city']} #Expansion #MoreCulturalCooking"""

    def _generate_special_event_post(self, post_num: int, date: datetime) -> str:
        """Generate special event announcement content."""
        events = [
            {
                "event_name": "GoedUitje Cultural Food Festival",
                "concept": "6 keukens, 1 dag, unlimited learning",
                "format": "Mini workshops van 45 min elk",
                "participating_chefs": "Al onze chef instructeurs + special guests",
                "ticket_structure": "Day pass voor alle workshops",
                "special_features": ["Live cooking demonstrations", "Cultural music performances", "Family-friendly activities", "Take-home recipe book"],
                "venue": "Grote zaal in Nijmegen centrum",
                "limited_aspect": "Slechts 100 tickets beschikbaar"
            },
            {
                "event_name": "Refugee Chef Pop-up Series",
                "concept": "Platform voor nieuwe chef talent",
                "format": "Maandelijkse pop-up dinners",
                "participating_chefs": "Statushouders met professionele kook achtergrond",
                "ticket_structure": "5-course dinner experience",
                "special_features": ["Personal chef stories", "100% proceeds naar chef", "Cultural education component", "Community networking"],
                "venue": "Verschillende Nijmegen locaties",
                "limited_aspect": "30 diners per evening"
            }
        ]

        event = random.choice(events)

        return f"""🌟 SPECIAL EVENT: {event['event_name']}

{event['concept']} - coming soon to Nijmegen! 🎪

**Format:** {event['format']} 📋

**Featuring:** {event['participating_chefs']} 👨‍🍳

**Tickets:** {event['ticket_structure']} 🎫

**Special features:**
🎯 {event['special_features'][0]}
🎯 {event['special_features'][1]}
🎯 {event['special_features'][2]}
🎯 {event['special_features'][3]}

**Locatie:** {event['venue']} 📍

**Limited:** {event['limited_aspect']} ⚡

Dit wordt onze grootste event tot nu toe! Een viering van food, cultuur en community in Nijmegen. 🌍❤️

**Early bird interesse? Reageer met 🎪**
Je krijgt dan first access zodra tickets beschikbaar zijn!

Deze events zijn altijd binnen uren uitverkocht!

#GoedUitje #SpecialEvent #CulturalFestival #Nijmegen #Community #LimitedTickets"""

    def create_content_distribution(self) -> List[Tuple[str, str]]:
        """Create distribution plan for 30 posts following strategy percentages."""
        posts = []

        # Cultural Education (25% = 8 posts)
        cultural_pillars = ["Proef de wereld", "Door Onze Ogen"]
        for i in range(8):
            pillar = cultural_pillars[i % 2]
            posts.append(("Cultural Education", pillar))

        # Community Stories (20% = 6 posts)
        for i in range(6):
            posts.append(("Community Stories", "Impressie boekingen"))

        # Behind-Scenes (15% = 5 posts)
        for i in range(5):
            posts.append(("Behind-Scenes", "Behind the Scenes"))

        # Seasonal (15% = 5 posts)
        seasonal_pillars = ["Proef de wereld", "Aankondigingen"]
        for i in range(5):
            pillar = seasonal_pillars[i % 2]
            posts.append(("Seasonal", pillar))

        # Expert Spotlights (10% = 3 posts)
        for i in range(3):
            posts.append(("Expert Spotlights", "Kijkje in de keuken"))

        # Team Building (5% = 2 posts)
        team_pillars = ["Stadsspel Snapshot", "Teamuitje Tip"]
        for i in range(2):
            pillar = team_pillars[i % 2]
            posts.append(("Team Building", pillar))

        # Announcements (5% = 1 post)
        posts.append(("Announcements", "Aankondigingen"))

        # Shuffle for natural distribution
        random.shuffle(posts)
        return posts

    def generate_all_posts(self) -> List[Dict]:
        """Generate all 30 Facebook posts."""
        distribution = self.create_content_distribution()
        all_posts = []

        for i, (category, pillar) in enumerate(distribution):
            post_number = i + 21  # Posts 21-50
            post_data = self.generate_post_content(post_number, category, pillar)
            all_posts.append(post_data)

        return all_posts

    def save_posts_to_files(self, posts: List[Dict], output_dir: str):
        """Save generated posts to individual files and summary."""
        os.makedirs(output_dir, exist_ok=True)

        # Save individual post files
        for post in posts:
            filename = f"post_{post['post_number']:02d}_{post['category'].replace(' ', '_').lower()}.md"
            filepath = os.path.join(output_dir, filename)

            content = f"""# Post {post['post_number']} - {post['category']}

**Date:** {post['date']}
**Category:** {post['category']}
**Content Pillar:** {post['pillar']}

## Content

{post['content']}

## Visual Requirements
{post['visual_requirements']}

## Call to Action
{post['cta']}

## Implementation Requirements
{post['requirements']}

---
Generated by GoedUitje Content Generation Pipeline
"""

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)

        # Save summary file
        summary = {
            "generation_date": datetime.now().isoformat(),
            "total_posts": len(posts),
            "distribution": {},
            "posts": posts
        }

        # Calculate actual distribution
        for post in posts:
            category = post['category']
            summary["distribution"][category] = summary["distribution"].get(category, 0) + 1

        summary_path = os.path.join(output_dir, "content_summary.json")
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)

        print(f"Generated {len(posts)} posts in {output_dir}")
        print("Distribution achieved:")
        for category, count in summary["distribution"].items():
            percentage = (count / len(posts)) * 100
            print(f"  {category}: {count} posts ({percentage:.1f}%)")

def main():
    """Main execution function."""
    print("🚀 Starting GoedUitje Content Generation Pipeline")
    print("=" * 50)

    generator = GoedUitjeContentGenerator()

    # Generate all posts
    print("📝 Generating 30 Facebook posts (posts 21-50)...")
    posts = generator.generate_all_posts()

    # Create output directory
    output_dir = "generated-content/facebook"

    # Save posts
    print(f"💾 Saving posts to {output_dir}...")
    generator.save_posts_to_files(posts, output_dir)

    print("\n✅ Content generation pipeline completed successfully!")
    print(f"📁 All files saved in: {output_dir}")
    print("\n🎯 Next steps:")
    print("1. Review generated content for brand voice alignment")
    print("2. Create visual assets according to pillar specifications")
    print("3. Schedule posts in content calendar")
    print("4. Monitor engagement and adjust strategy as needed")

if __name__ == "__main__":
    main()