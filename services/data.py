"""
Curated seed data - a direct Python port of the original src/data.ts.
Used to populate the `movies` table on first run, and to power the
Quiz question set and genre description cards.

Poster/backdrop images are generated via get_genre_placeholder_image()
rather than hardcoded external URLs, so every image is guaranteed to
render (no dependency on guessing a real TMDB/Unsplash photo ID).
"""

from services.utils import get_genre_placeholder_image

_RAW_MOVIES = [
    {
        'id': 'm1', 'title': 'Interstellar', 'year': 2014, 'rating': 8.7, 'runtime': '169 min',
        'genres': ['Sci-Fi', 'Drama', 'Adventure'],
        'description': "A team of explorers travel through a wormhole in space in an attempt to ensure humanity's survival on a dying Earth.",
        'fullSynopsis': 'When Earth becomes uninhabitable due to blights and dust storms, a team of courageous explorers, led by former NASA pilot Cooper, embarks on a desperate interstellar voyage through a newly discovered wormhole. Guided by theoretical calculations, they search for habitable worlds across the galaxy while fighting time dilatation and leaving families behind.',
        'trailerUrl': 'zSWdZVtXT7U', 'director': 'Christopher Nolan',
        'cast': ['Matthew McConaughey', 'Anne Hathaway', 'Jessica Chastain', 'Michael Caine'],
        'createdBy': 'system',
    },
    {
        'id': 'm2', 'title': 'Inception', 'year': 2010, 'rating': 8.8, 'runtime': '148 min',
        'genres': ['Sci-Fi', 'Action', 'Thriller'],
        'description': 'A thief who steals corporate secrets through the use of dream-sharing technology is given the inverse task of planting an idea.',
        'fullSynopsis': "Dom Cobb is a skilled thief, the absolute best in the dangerous art of extraction, stealing valuable secrets from deep within the subconscious during the dream state. Cobb's rare ability has made him a coveted player in this treacherous new world of corporate espionage, but it has also made him an international fugitive. Now, he is offered a chance at redemption: planting an idea (inception) instead of stealing one.",
        'trailerUrl': 'YoHD9XEInc0', 'director': 'Christopher Nolan',
        'cast': ['Leonardo DiCaprio', 'Joseph Gordon-Levitt', 'Elliot Page', 'Tom Hardy'],
        'createdBy': 'system',
    },
    {
        'id': 'm3', 'title': 'The Dark Knight', 'year': 2008, 'rating': 9.0, 'runtime': '152 min',
        'genres': ['Action', 'Crime', 'Drama'],
        'description': 'When the menace known as the Joker wreaks havoc and chaos on the people of Gotham, Batman must accept one of the greatest psychological and physical tests.',
        'fullSynopsis': 'With the help of allies Lt. Jim Gordon and DA Harvey Dent, Batman has been able to keep a tight lid on crime in Gotham City. But when a vile young criminal mastermind calling himself "The Joker" plunges Gotham into anarchy, the Caped Crusader begins to walk a fine line between heroism and vigilantism.',
        'trailerUrl': 'EXeTwQWrcwY', 'director': 'Christopher Nolan',
        'cast': ['Christian Bale', 'Heath Ledger', 'Aaron Eckhart', 'Maggie Gyllenhaal'],
        'createdBy': 'system',
    },
    {
        'id': 'm4', 'title': 'The Grand Budapest Hotel', 'year': 2014, 'rating': 8.1, 'runtime': '99 min',
        'genres': ['Comedy', 'Drama'],
        'description': 'A writer relates his adventures at a renowned European resort hotel between the first and second World Wars.',
        'fullSynopsis': 'The Grand Budapest Hotel recounts the adventures of Gustave H, a legendary concierge at a famous European hotel between the wars, and Zero Moustafa, the lobby boy who becomes his most trusted friend. The story involves the theft and recovery of a priceless Renaissance painting and the battle for an enormous family fortune.',
        'trailerUrl': '1Fg5iWmQjwk', 'director': 'Wes Anderson',
        'cast': ['Ralph Fiennes', 'F. Murray Abraham', 'Mathieu Amalric', 'Adrien Brody'],
        'createdBy': 'system',
    },
    {
        'id': 'm5', 'title': 'Whiplash', 'year': 2014, 'rating': 8.5, 'runtime': '106 min',
        'genres': ['Drama', 'Thriller'],
        'description': 'A promising young drummer enrolls at a cut-throat music conservatory where his dreams of greatness are mentored by an abusive instructor.',
        'fullSynopsis': "Andrew Neiman is an ambitious young jazz drummer, single-minded in his pursuit to rise to the top of his elite East Coast music conservatory. Terence Fletcher, an instructor equally known for his terrifying teaching methods, discovers Andrew and transfers the aspiring drummer into his band, forever changing the young man's life.",
        'trailerUrl': '7d_jQC6WpC0', 'director': 'Damien Chazelle',
        'cast': ['Miles Teller', 'J.K. Simmons', 'Paul Reiser', 'Melissa Benoist'],
        'createdBy': 'system',
    },
    {
        'id': 'm6', 'title': 'Knives Out', 'year': 2019, 'rating': 7.9, 'runtime': '130 min',
        'genres': ['Comedy', 'Mystery', 'Thriller', 'Crime'],
        'description': 'A detective investigates the death of a patriarch of an eccentric, combative family.',
        'fullSynopsis': "When renowned crime novelist Harlan Thrombey is found dead at his estate just after his 85th birthday, the inquisitive and debonair Detective Benoit Blanc is mysteriously enlisted to investigate. From Harlan's dysfunctional family to his devoted staff, Blanc sifts through a web of red herrings and self-serving lies to uncover the truth.",
        'trailerUrl': 'qGqiHJTsRkQ', 'director': 'Rian Johnson',
        'cast': ['Daniel Craig', 'Chris Evans', 'Ana de Armas', 'Jamie Lee Curtis'],
        'createdBy': 'system',
    },
    {
        'id': 'm7', 'title': 'Spider-Man: Into the Spider-Verse', 'year': 2018, 'rating': 8.4, 'runtime': '117 min',
        'genres': ['Animation', 'Action', 'Adventure', 'Sci-Fi'],
        'description': 'Teen Miles Morales becomes the Spider-Man of his universe, and must join with five spider-powered individuals from other dimensions to stop a threat.',
        'fullSynopsis': 'Miles Morales is a Brooklyn teenager juggling school, family, and being a newly minted Spider-Man. But when Wilson "Kingpin" Fisk builds a super collider, it pulls other webslingers from different dimensions into Miles\' world. Together, they must train Miles to master his powers and defeat Kingpin to return home.',
        'trailerUrl': 'g4HnNuz3QDg', 'director': 'Bob Persichetti',
        'cast': ['Shameik Moore', 'Jake Johnson', 'Hailee Steinfeld', 'Mahershala Ali'],
        'createdBy': 'system',
    },
    {
        'id': 'm8', 'title': 'Parasite', 'year': 2019, 'rating': 8.5, 'runtime': '132 min',
        'genres': ['Drama', 'Thriller', 'Comedy'],
        'description': 'Greed and class discrimination threaten the newly formed symbiotic relationship between the wealthy Park family and the destitute Kim clan.',
        'fullSynopsis': 'The Kim family are all unemployed, living in a squalid semi-basement apartment. When the son, Ki-woo, secures a job tutoring the daughter of the wealthy Park family, the opportunistic Kims gradually scheme their way into the household as domestic workers, initiating a chaotic chain of events that escalates into tragedy.',
        'trailerUrl': '5xH0HfJHsaY', 'director': 'Bong Joon Ho',
        'cast': ['Song Kang-ho', 'Lee Sun-kyun', 'Cho Yeo-jeong', 'Choi Woo-shik'],
        'createdBy': 'system',
    },
    {
        'id': 'm9', 'title': 'Dune: Part Two', 'year': 2024, 'rating': 8.6, 'runtime': '166 min',
        'genres': ['Sci-Fi', 'Adventure', 'Action'],
        'description': 'Paul Atreides unites with Chani and the Fremen while seeking revenge against the conspirators who destroyed his family.',
        'fullSynopsis': 'Dune: Part Two explores the mythic journey of Paul Atreides as he unites with Chani and the Fremen while on a path of revenge against the conspirators who destroyed his family. Facing a choice between the love of his life and the fate of the known universe, he endeavors to prevent a terrible future only he can foresee.',
        'trailerUrl': 'Way9Dexny3w', 'director': 'Denis Villeneuve',
        'cast': ['Timothée Chalamet', 'Zendaya', 'Rebecca Ferguson', 'Austin Butler'],
        'createdBy': 'system',
    },
    {
        'id': 'm10', 'title': 'Get Out', 'year': 2017, 'rating': 7.8, 'runtime': '104 min',
        'genres': ['Thriller', 'Horror', 'Mystery'],
        'description': "A young African-American visits his white girlfriend's parents for the weekend, where his simmering uneasiness about their reception eventually reaches a boiling point.",
        'fullSynopsis': 'Now that Chris and his girlfriend, Rose, have reached the meet-the-parents milestone, she invites him for a weekend getaway upstate with Missy and Dean. At first, Chris reads the family\'s overly accommodating behavior as nervous attempts to deal with their daughter\'s interracial relationship, but as the weekend progresses, a series of increasingly disturbing discoveries lead him to a truth that he could have never imagined.',
        'trailerUrl': 'sRfnevzU9Us', 'director': 'Jordan Peele',
        'cast': ['Daniel Kaluuya', 'Allison Williams', 'Bradley Whitford', 'Catherine Keener'],
        'createdBy': 'system',
    },
    {
        'id': 'm11', 'title': 'Everything Everywhere All at Once', 'year': 2022, 'rating': 8.7, 'runtime': '139 min',
        'genres': ['Action', 'Comedy', 'Drama', 'Sci-Fi'],
        'description': 'A middle-aged Chinese immigrant is swept up into an insane adventure in which she alone can save existence by exploring other universes and connecting with the lives she could have led.',
        'fullSynopsis': 'When an interdimensional rupture unravels reality, an unlikely hero must channel her newfound powers to fight bizarre and bewildering dangers from the multiverse, while the fate of the world hangs in the balance. All the while, she must complete her taxes and save her breaking family.',
        'trailerUrl': 'wxN1T1uxQ2g', 'director': 'Daniel Kwan, Daniel Scheinert',
        'cast': ['Michelle Yeoh', 'Stephanie Hsu', 'Ke Huy Quan', 'Jamie Lee Curtis'],
        'createdBy': 'system',
    },
    {
        'id': 'm12', 'title': 'The Conjuring', 'year': 2013, 'rating': 7.5, 'runtime': '112 min',
        'genres': ['Horror', 'Mystery', 'Thriller'],
        'description': 'Paranormal investigators Ed and Lorraine Warren work to help a family terrorized by a dark presence in their farmhouse.',
        'fullSynopsis': 'In 1971, Carolyn and Roger Perron move their family into a dilapidated Rhode Island farmhouse and soon start experiencing terrifying, inexplicable supernatural events. Desperate, Carolyn contacts the noted paranormal investigators Ed and Lorraine Warren to examine the house. What they discover is a demonic entity that threatens the Warrens themselves.',
        'trailerUrl': 'k10ETZ42q5o', 'director': 'James Wan',
        'cast': ['Vera Farmiga', 'Patrick Wilson', 'Lili Taylor', 'Ron Livingston'],
        'createdBy': 'system',
    },
    {
        'id': 'm13', 'title': 'La La Land', 'year': 2016, 'rating': 8.0, 'runtime': '128 min',
        'genres': ['Romance', 'Drama', 'Comedy'],
        'description': 'A jazz pianist falls for an aspiring actress in Los Angeles, as they juggle their creative ambitions against their growing romance.',
        'fullSynopsis': 'Mia, an aspiring actress, serves lattes to movie stars in between auditions and Sebastian, a jazz musician, scrapes by playing cocktail party gigs in dingy bars, but as success mounts they are faced with decisions that begin to fray the fragile fabric of their love affair, and the film ultimately asks the question: how far would you go to fulfill your dreams?',
        'trailerUrl': '0pdqf4P9MB8', 'director': 'Damien Chazelle',
        'cast': ['Ryan Gosling', 'Emma Stone', 'John Legend', 'Rosemarie DeWitt'],
        'createdBy': 'system',
    },
    {
        'id': 'm14', 'title': 'Spirited Away', 'year': 2001, 'rating': 8.6, 'runtime': '125 min',
        'genres': ['Animation', 'Fantasy', 'Adventure'],
        'description': "A young girl wanders into a world ruled by gods, witches, and spirits, and must find a way to free herself and return to the human world.",
        'fullSynopsis': "During her family's move to the suburbs, a sullen 10-year-old girl wanders into a world ruled by gods, witches, and spirits, and where humans are changed into beasts. Trapped, she must summon all her courage, working in the spirits' bathhouse to earn her parents' freedom and her own.",
        'trailerUrl': 'ByXuk9QqQkk', 'director': 'Hayao Miyazaki',
        'cast': ['Rumi Hiiragi', 'Miyu Irino', 'Mari Natsuki', 'Takashi Naitô'],
        'createdBy': 'system',
    },
    {
        'id': 'm15', 'title': 'Mad Max: Fury Road', 'year': 2015, 'rating': 8.1, 'runtime': '120 min',
        'genres': ['Action', 'Adventure', 'Sci-Fi'],
        'description': 'In a post-apocalyptic wasteland, a woman rebels against a tyrannical ruler in search for her homeland with the aid of a group of female prisoners and a drifter.',
        'fullSynopsis': "Years after the collapse of civilization, the tyrannical Immortan Joe rules the wasteland from the Citadel. When rebellious Imperator Furiosa attempts to flee with his five wives in a war rig, Joe and his army give chase, joined by a captured drifter named Max, in a high-octane chase for survival and redemption across an unforgiving desert.",
        'trailerUrl': 'hEJnMQG9ev8', 'director': 'George Miller',
        'cast': ['Tom Hardy', 'Charlize Theron', 'Nicholas Hoult', 'Hugh Keays-Byrne'],
        'createdBy': 'system',
    },
    {
        'id': 'm16', 'title': 'The Princess Bride', 'year': 1987, 'rating': 8.0, 'runtime': '98 min',
        'genres': ['Fantasy', 'Romance', 'Comedy', 'Adventure'],
        'description': "A grandfather reads his sick grandson a story about a farmhand who must rescue his true love from an evil prince, encountering giants, swordsmen, and more along the way.",
        'fullSynopsis': "As a boy recuperates from illness, his grandfather visits and reads him a story called The Princess Bride, involving a farm boy-turned-pirate who encounters numerous obstacles, enemies and allies in his quest to be reunited with his true love, all while a battle of wits with a Sicilian rages on.",
        'trailerUrl': 'WT-84-9uOEQ', 'director': 'Rob Reiner',
        'cast': ['Cary Elwes', 'Robin Wright', 'Mandy Patinkin', 'André the Giant'],
        'createdBy': 'system',
    },
]


def _build_movies():
    movies = []
    for raw in _RAW_MOVIES:
        movie = dict(raw)
        movie['posterUrl'] = get_genre_placeholder_image(movie['genres'], movie['title'], 'poster')
        movie['backdropUrl'] = get_genre_placeholder_image(movie['genres'], movie['title'], 'backdrop')
        movies.append(movie)
    return movies


CURATED_MOVIES = _build_movies()

GENRE_DESCRIPTIONS = {
    'Action': 'High adrenaline fights, gunfights, and explosive chases.',
    'Adventure': 'Epic journeys, quest-driven narratives, and exciting worlds.',
    'Comedy': 'Laugh-out-loud humors, witty stories, and lighthearted fun.',
    'Drama': 'Intense human experiences, emotional plots, and character growth.',
    'Romance': 'Heartwarming love stories, emotional bonds, and connections.',
    'Thriller': 'Suspenseful plots, heavy tension, and constant surprises.',
    'Horror': 'Spooky atmospheres, jump scares, and psychological fears.',
    'Sci-Fi': 'Futuristic technologies, physics wonders, and space journeys.',
    'Mystery': 'Puzzles to solve, crime investigations, and secrets.',
    'Fantasy': 'Magic, mythical creatures, and ancient legends.',
    'Animation': 'Fascinating visual styles, wholesome stories, or high-octane cartoon action.',
    'Crime': 'Underworld structures, detective minds, and complex heists.',
}

QUESTIONS = [
    {
        'id': 'mood', 'title': 'How are you feeling today?', 'type': 'single',
        'options': ['Happy', 'Excited', 'Relaxed', 'Romantic', 'Curious', 'Adventurous', 'Emotional', 'Stressed'],
    },
    {
        'id': 'watchWith', 'title': 'Who are you watching with?', 'type': 'single',
        'options': ['Alone', 'Friends', 'Family', 'Partner', 'Kids'],
    },
    {
        'id': 'genres', 'title': 'Which genres do you enjoy?', 'type': 'multi',
        'options': ['Action', 'Adventure', 'Comedy', 'Drama', 'Romance', 'Thriller', 'Horror', 'Sci-Fi', 'Mystery', 'Fantasy', 'Animation', 'Crime'],
    },
    {
        'id': 'duration', 'title': 'How much time do you have?', 'type': 'single',
        'options': ['Under 90 minutes', '90–120 minutes', 'Over 2 hours', 'Any duration'],
    },
    {
        'id': 'experience', 'title': 'What kind of experience do you want?', 'type': 'single',
        'options': ['Mind-Blowing', 'Funny', 'Emotional', 'Inspiring', 'Thrilling', 'Feel-Good', 'Thought-Provoking', 'Action Packed'],
    },
    {
        'id': 'preference', 'title': 'Choose one special preference.', 'type': 'single',
        'options': ['Oscar Winners', 'Hidden Gems', 'IMDb Top Rated', 'Plot Twists', 'Based on True Story', 'Superhero Movies', 'Space Movies', 'No Preference'],
    },
]
