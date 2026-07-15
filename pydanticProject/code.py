from movie_parser import parse_movie_description

user_text = input("Enter movie description:\n")

try:
    parsed_movie = parse_movie_description(user_text)

    print("\nParsed Movie Object:\n")
    print(parsed_movie)

    print("\nDictionary Output:\n")
    print(parsed_movie.model_dump())

except Exception as e:
    print("\nParsing Error:")
    print(e)
