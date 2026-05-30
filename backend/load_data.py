"""
load_data.py - Loads and seeds the movie database with a curated embedded dataset.
Run: python load_data.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import engine, Base, SessionLocal, Movie, create_tables
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MOVIES = [
    {"id": 1, "title": "The Shawshank Redemption", "genre": "Drama", "overview": "Two imprisoned men bond over a number of years, finding solace and eventual redemption through acts of common decency.", "release_year": 1994, "rating": 9.3, "poster_path": "https://image.tmdb.org/t/p/w500/q6y0Go1tsGEsmtFryDOJo3dEmqu.jpg"},
    {"id": 2, "title": "The Godfather", "genre": "Crime|Drama", "overview": "The aging patriarch of an organized crime dynasty transfers control of his clandestine empire to his reluctant son.", "release_year": 1972, "rating": 9.2, "poster_path": "https://image.tmdb.org/t/p/w500/3bhkrj58Vtu7enYsLLeWorkmTQU.jpg"},
    {"id": 3, "title": "The Dark Knight", "genre": "Action|Crime|Drama", "overview": "When the menace known as the Joker wreaks havoc and chaos on the people of Gotham, Batman must accept one of the greatest psychological and physical tests of his ability to fight injustice.", "release_year": 2008, "rating": 9.0, "poster_path": "https://image.tmdb.org/t/p/w500/qJ2tW6WMUDux911r6m7haRef0WH.jpg"},
    {"id": 4, "title": "Pulp Fiction", "genre": "Crime|Drama", "overview": "The lives of two mob hitmen, a boxer, a gangster and his wife intertwine in four tales of violence and redemption.", "release_year": 1994, "rating": 8.9, "poster_path": "https://image.tmdb.org/t/p/w500/d5iIlFn5s0ImszYzBPb8JPIfbXD.jpg"},
    {"id": 5, "title": "Schindler's List", "genre": "Biography|Drama|History", "overview": "In German-occupied Poland during World War II, industrialist Oskar Schindler gradually becomes concerned for his Jewish workforce after witnessing their persecution by the Nazis.", "release_year": 1993, "rating": 9.0, "poster_path": "https://image.tmdb.org/t/p/w500/sF1U4EUQS8YHUYjNl3pMGNIQyr0.jpg"},
    {"id": 6, "title": "The Lord of the Rings: The Return of the King", "genre": "Adventure|Drama|Fantasy", "overview": "Gandalf and Aragorn lead the World of Men against Sauron's army to draw his gaze from Frodo and Sam as they approach Mount Doom with the One Ring.", "release_year": 2003, "rating": 9.0, "poster_path": "https://image.tmdb.org/t/p/w500/rCzpDGLbOoPwLjy3OAm5NUPOTrC.jpg"},
    {"id": 7, "title": "Forrest Gump", "genre": "Comedy|Drama|Romance", "overview": "The presidencies of Kennedy and Johnson, the Vietnam War, the Watergate scandal and other historical events unfold from the perspective of an Alabama man with an IQ of 75.", "release_year": 1994, "rating": 8.8, "poster_path": "https://image.tmdb.org/t/p/w500/arw2vcBveWOVZr6pxd9XTd1TdQa.jpg"},
    {"id": 8, "title": "Inception", "genre": "Action|Adventure|Sci-Fi", "overview": "A thief who steals corporate secrets through the use of dream-sharing technology is given the inverse task of planting an idea into the mind of a C.E.O.", "release_year": 2010, "rating": 8.8, "poster_path": "https://image.tmdb.org/t/p/w500/9gk7adHYeDvHkCSEqAvQNLV5Uge.jpg"},
    {"id": 9, "title": "The Matrix", "genre": "Action|Sci-Fi", "overview": "When a beautiful stranger leads computer hacker Neo to a forbidding underworld, he discovers the shocking truth: the life he knows is the elaborate deception of an evil cyber-intelligence.", "release_year": 1999, "rating": 8.7, "poster_path": "https://image.tmdb.org/t/p/w500/f89U3ADr1oiB1s9GkdPOEpXUk5H.jpg"},
    {"id": 10, "title": "Goodfellas", "genre": "Biography|Crime|Drama", "overview": "The story of Henry Hill and his life in the mob, covering his relationship with his wife Karen Hill and his mob partners Jimmy Conway and Tommy DeVito.", "release_year": 1990, "rating": 8.7, "poster_path": "https://image.tmdb.org/t/p/w500/aKuFiU82s5ISJpGZp7YkIr3kCUd.jpg"},
    {"id": 11, "title": "Interstellar", "genre": "Adventure|Drama|Sci-Fi", "overview": "A team of explorers travel through a wormhole in space in an attempt to ensure humanity's survival.", "release_year": 2014, "rating": 8.6, "poster_path": "https://image.tmdb.org/t/p/w500/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg"},
    {"id": 12, "title": "The Silence of the Lambs", "genre": "Crime|Drama|Thriller", "overview": "A young F.B.I. cadet must receive the help of an incarcerated and manipulative cannibal killer to help catch another serial killer.", "release_year": 1991, "rating": 8.6, "poster_path": "https://image.tmdb.org/t/p/w500/uS9m8OBk1A8eM9I042bx8XXpqAq.jpg"},
    {"id": 13, "title": "Se7en", "genre": "Crime|Drama|Mystery", "overview": "Two detectives, a rookie and a veteran, hunt a serial killer who uses the seven deadly sins as his motives.", "release_year": 1995, "rating": 8.6, "poster_path": "https://image.tmdb.org/t/p/w500/6yoghtyTpznpBik8EngEmJskVUO.jpg"},
    {"id": 14, "title": "Fight Club", "genre": "Drama", "overview": "An insomniac office worker and a devil-may-care soapmaker form an underground fight club that evolves into something much, much more.", "release_year": 1999, "rating": 8.8, "poster_path": "https://image.tmdb.org/t/p/w500/pB8BM7pdSp6B6Ih7QZ4DrQ3PmJK.jpg"},
    {"id": 15, "title": "The Lord of the Rings: The Fellowship of the Ring", "genre": "Adventure|Fantasy", "overview": "A meek Hobbit from the Shire and eight companions set out on a journey to destroy the powerful One Ring and save Middle-earth from the Dark Lord Sauron.", "release_year": 2001, "rating": 8.8, "poster_path": "https://image.tmdb.org/t/p/w500/6oom5QYQ2yQTMJIbnvbkBL9cHo6.jpg"},
    {"id": 16, "title": "Star Wars: A New Hope", "genre": "Action|Adventure|Sci-Fi", "overview": "Luke Skywalker joins forces with a Jedi Knight, a cocky pilot, a Wookiee and two droids to save the galaxy from the Empire's world-destroying battle station.", "release_year": 1977, "rating": 8.6, "poster_path": "https://image.tmdb.org/t/p/w500/6FfCtAuVAW8XJjZ7eWeLibRLWTw.jpg"},
    {"id": 17, "title": "Parasite", "genre": "Comedy|Drama|Thriller", "overview": "Greed and class discrimination threaten the newly formed symbiotic relationship between the wealthy Park family and the destitute Kim clan.", "release_year": 2019, "rating": 8.5, "poster_path": "https://image.tmdb.org/t/p/w500/7IiTTgloJzvGI1TAYymCfbfl3vT.jpg"},
    {"id": 18, "title": "The Usual Suspects", "genre": "Crime|Mystery|Thriller", "overview": "A sole survivor tells of the twisty events leading up to a horrific gun battle on a boat, which began when five criminals met at a seemingly random police lineup.", "release_year": 1995, "rating": 8.5, "poster_path": "https://image.tmdb.org/t/p/w500/bUhhf5fXBQBNEJrA87xGX3Vkicq.jpg"},
    {"id": 19, "title": "The Lion King", "genre": "Animation|Adventure|Drama", "overview": "Lion prince Simba and his father are targeted by his bitter uncle, who wants to ascend the throne himself.", "release_year": 1994, "rating": 8.5, "poster_path": "https://image.tmdb.org/t/p/w500/sKCr78MXSLixwmZ8DyJLrpMsd15.jpg"},
    {"id": 20, "title": "Saving Private Ryan", "genre": "Drama|War", "overview": "Following the Normandy Landings, a group of U.S. soldiers go behind enemy lines to retrieve a paratrooper whose brothers have been killed in action.", "release_year": 1998, "rating": 8.6, "poster_path": "https://image.tmdb.org/t/p/w500/uqx37cS8cpHg8U35f9U5IBlrCV3.jpg"},
    {"id": 21, "title": "Spirited Away", "genre": "Animation|Adventure|Family", "overview": "During her family's move to the suburbs, a sullen 10-year-old girl wanders into a world ruled by gods, witches, and spirits, and where humans are changed into beasts.", "release_year": 2001, "rating": 8.6, "poster_path": "https://image.tmdb.org/t/p/w500/39wmItIWsg5sZMyRUHLkWBcuVCM.jpg"},
    {"id": 22, "title": "Whiplash", "genre": "Drama|Music", "overview": "A promising young drummer enrolls at a cut-throat music conservatory where his dreams of greatness are mentored by an instructor who will stop at nothing to realize a student's potential.", "release_year": 2014, "rating": 8.5, "poster_path": "https://image.tmdb.org/t/p/w500/7fn624j5lj3xTme2SgiLCeuedmO.jpg"},
    {"id": 23, "title": "The Prestige", "genre": "Drama|Mystery|Sci-Fi", "overview": "After a tragic accident, two stage magicians engage in a battle to create the ultimate illusion while sacrificing everything they have to outwit each other.", "release_year": 2006, "rating": 8.5, "poster_path": "https://image.tmdb.org/t/p/w500/bdN3gXuIZYaJP6Ih96wDDRyCfnN.jpg"},
    {"id": 24, "title": "Gladiator", "genre": "Action|Adventure|Drama", "overview": "A former Roman General sets out to exact vengeance against the corrupt emperor who murdered his family and sent him into slavery.", "release_year": 2000, "rating": 8.5, "poster_path": "https://image.tmdb.org/t/p/w500/ty8TGRuvJLPUmAR1H1nRIsgwvim.jpg"},
    {"id": 25, "title": "The Green Mile", "genre": "Crime|Drama|Fantasy", "overview": "The lives of guards on Death Row are affected by one of their charges: a black man accused of child murder and rape, yet who has a mysterious gift.", "release_year": 1999, "rating": 8.6, "poster_path": "https://image.tmdb.org/t/p/w500/velWPhVMQeQKcxggNEU8YmIo52R.jpg"},
    {"id": 26, "title": "Avengers: Endgame", "genre": "Action|Adventure|Sci-Fi", "overview": "After the devastating events of Infinity War, the Avengers assemble once more to reverse Thanos's actions and restore balance to the universe.", "release_year": 2019, "rating": 8.4, "poster_path": "https://image.tmdb.org/t/p/w500/or06FN3Dka5tukK1e9sl16pB3iy.jpg"},
    {"id": 27, "title": "Joker", "genre": "Crime|Drama|Thriller", "overview": "In Gotham City, mentally troubled comedian Arthur Fleck is disregarded and mistreated by society. He then embarks on a downward spiral of revolution and bloody crime.", "release_year": 2019, "rating": 8.4, "poster_path": "https://image.tmdb.org/t/p/w500/udDclJoHjfjb8Ekgsd4FDteOkCU.jpg"},
    {"id": 28, "title": "The Departed", "genre": "Crime|Drama|Thriller", "overview": "An undercover cop and a mole in the police attempt to identify each other while infiltrating an Irish gang in South Boston.", "release_year": 2006, "rating": 8.5, "poster_path": "https://image.tmdb.org/t/p/w500/nT97ifVT2J1yMQmeq20Qblg61T.jpg"},
    {"id": 29, "title": "Memento", "genre": "Mystery|Thriller", "overview": "A man with short-term memory loss attempts to track down his wife's murderer.", "release_year": 2000, "rating": 8.4, "poster_path": "https://image.tmdb.org/t/p/w500/yuNs09hvpHVU1cBTCAk9zxsL2oW.jpg"},
    {"id": 30, "title": "Blade Runner 2049", "genre": "Drama|Mystery|Sci-Fi", "overview": "A young blade runner's discovery of a long-buried secret leads him to track down former blade runner Rick Deckard, who's been missing for thirty years.", "release_year": 2017, "rating": 8.0, "poster_path": "https://image.tmdb.org/t/p/w500/gajva2L0rPYkEWjzgFlBXCAVBE5.jpg"},
    {"id": 31, "title": "La La Land", "genre": "Comedy|Drama|Music|Romance", "overview": "While navigating their careers in Los Angeles, a pianist and an actress fall in love while attempting to reconcile their aspirations for the future.", "release_year": 2016, "rating": 8.0, "poster_path": "https://image.tmdb.org/t/p/w500/uDO8zWDhfWwoFdKS4fzkUJt0Rf0.jpg"},
    {"id": 32, "title": "Dune", "genre": "Action|Adventure|Drama|Sci-Fi", "overview": "A noble family becomes embroiled in a war for control over the galaxy's most valuable asset while its heir becomes troubled by visions of a dark future.", "release_year": 2021, "rating": 8.0, "poster_path": "https://image.tmdb.org/t/p/w500/d5NXSklpcvweasUDhdV2Xk5MHYD.jpg"},
    {"id": 33, "title": "Everything Everywhere All at Once", "genre": "Action|Adventure|Comedy|Sci-Fi", "overview": "An aging Chinese immigrant is swept up in an insane adventure, where she alone can save the world by exploring other universes connecting with the lives she could have led.", "release_year": 2022, "rating": 7.8, "poster_path": "https://image.tmdb.org/t/p/w500/w3LxiVYdWWRvEVdn5RYq6jIqkb1.jpg"},
    {"id": 34, "title": "Oppenheimer", "genre": "Biography|Drama|History", "overview": "The story of American scientist J. Robert Oppenheimer and his role in the development of the atomic bomb during World War II.", "release_year": 2023, "rating": 8.3, "poster_path": "https://image.tmdb.org/t/p/w500/8Gxv8gSFCU0XGDykEGv7zR1n2ua.jpg"},
    {"id": 35, "title": "Barbie", "genre": "Adventure|Comedy|Fantasy", "overview": "Barbie and Ken are having the time of their lives in the colorful and seemingly perfect world of Barbie Land. When they get a chance to go to the real world, Barbie faces an identity crisis.", "release_year": 2023, "rating": 6.9, "poster_path": "https://image.tmdb.org/t/p/w500/iuFNMS8vlzmfa8wrThiAblqdVs.jpg"},
    {"id": 36, "title": "Killers of the Flower Moon", "genre": "Crime|Drama|History|Western", "overview": "Members of the Osage Nation in the United States are murdered under mysterious circumstances in the 1920s, sparking a major FBI investigation.", "release_year": 2023, "rating": 7.7, "poster_path": "https://image.tmdb.org/t/p/w500/dB6jUSMTsqxbPEz4MBDkGEBk7gx.jpg"},
    {"id": 37, "title": "The Grand Budapest Hotel", "genre": "Adventure|Comedy|Crime", "overview": "A writer encounters the owner of an aging high-class hotel who tells him of his early years serving as a lobby boy in the hotel's glorious years.", "release_year": 2014, "rating": 8.1, "poster_path": "https://image.tmdb.org/t/p/w500/nX5XotM9yprCKarRH4fzOq1VM1J.jpg"},
    {"id": 38, "title": "Her", "genre": "Drama|Romance|Sci-Fi", "overview": "In a near future, a lonely writer develops an unlikely relationship with an operating system designed to meet his every need.", "release_year": 2013, "rating": 8.0, "poster_path": "https://image.tmdb.org/t/p/w500/sPjagaB8znFBx0oSEiLJ4IAQY6.jpg"},
    {"id": 39, "title": "1917", "genre": "Drama|War", "overview": "As a regiment assembles to wage war deep in enemy territory, two soldiers are assigned to race against time and deliver a message that will stop 1,600 men from walking straight into a deadly trap.", "release_year": 2019, "rating": 8.2, "poster_path": "https://image.tmdb.org/t/p/w500/iZf0KyrE25z1sage4SYQLMjMhdl.jpg"},
    {"id": 40, "title": "Coco", "genre": "Animation|Adventure|Family|Fantasy|Music", "overview": "Aspiring musician Miguel, confronted with his family's ban on music, enters the Land of the Dead to find his great-great-grandfather, a legendary singer.", "release_year": 2017, "rating": 8.4, "poster_path": "https://image.tmdb.org/t/p/w500/gGEsBPAijhVUFoiNpgZXqRVWJt2.jpg"},
    {"id": 41, "title": "The Wolf of Wall Street", "genre": "Biography|Comedy|Crime|Drama", "overview": "Based on the true story of Jordan Belfort, from his rise to a wealthy stock-broker living the high life to his fall involving crime, corruption and the federal government.", "release_year": 2013, "rating": 8.2, "poster_path": "https://image.tmdb.org/t/p/w500/34m2tygAYBGqA9MXKhRDtzYd4Yd.jpg"},
    {"id": 42, "title": "No Country for Old Men", "genre": "Crime|Drama|Thriller", "overview": "Violence and mayhem ensue after a hunter stumbles upon a drug deal gone wrong and more than two million dollars in cash near the Rio Grande.", "release_year": 2007, "rating": 8.2, "poster_path": "https://image.tmdb.org/t/p/w500/6d5XOczc2bYJSrLadDFVFBgEEn4.jpg"},
    {"id": 43, "title": "Alien", "genre": "Horror|Sci-Fi", "overview": "After a space merchant vessel receives an unknown transmission as a distress call, one of the crew is attacked by a mysterious life form and they soon realize that its life cycle has merely begun.", "release_year": 1979, "rating": 8.5, "poster_path": "https://image.tmdb.org/t/p/w500/vfrQk5IPloGg1v9Rzbh2Eg3VGyM.jpg"},
    {"id": 44, "title": "The Truman Show", "genre": "Comedy|Drama", "overview": "An insurance salesman discovers his whole life is actually a reality TV show.", "release_year": 1998, "rating": 8.1, "poster_path": "https://image.tmdb.org/t/p/w500/vuza0WqY239yBXOadKlGwJsZJFE.jpg"},
    {"id": 45, "title": "Eternal Sunshine of the Spotless Mind", "genre": "Drama|Romance|Sci-Fi", "overview": "When their relationship turns sour, a couple undergoes a medical procedure to have each other erased from their memories.", "release_year": 2004, "rating": 8.3, "poster_path": "https://image.tmdb.org/t/p/w500/5MwkWH9tYHv3mV9OdYTMR5qreIz.jpg"},
]


def load_movies():
    create_tables()
    db = SessionLocal()

    try:
        existing = db.query(Movie).count()
        if existing > 0:
            logger.info(f"Database already has {existing} movies. Skipping seed.")
            return existing

        movies_added = 0
        for movie_data in MOVIES:
            movie = Movie(**movie_data)
            db.add(movie)
            movies_added += 1

        db.commit()
        logger.info(f"Successfully loaded {movies_added} movies into the database.")
        return movies_added

    except Exception as e:
        db.rollback()
        logger.error(f"Error loading movies: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    count = load_movies()
    print(f"✅ Database seeded with {count} movies.")
