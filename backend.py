import os
import requests
import re

PATH_ASSETS = os.path.join(os.getcwd(), 'assets')


def get_full_en_word_txt(txt_save_path: str) -> str:
    file_name = 'full_en_word_list.txt'
    full_file_path = os.path.join(txt_save_path, file_name)
    
    # check if file exists localy
    if not os.path.exists(full_file_path):
        os.makedirs(txt_save_path, exist_ok=True)

        # get file from github
        print('Retrieving English words list from github...')
        url = r'https://raw.githubusercontent.com/dwyl/english-words/refs/heads/master/words_alpha.txt'
        # Thank you "dwyl" for providing a large English dictionary for free!
        # https://github.com/dwyl/english-words
        r = requests.get(url)
        words_txt = r.text

        # save localy so as to not bother github
        with open(full_file_path, 'w') as f:
            f.write(words_txt)

    return full_file_path


def get_five_word_set(txt_read_path: str, list_save_path: str) -> set:
    with open(txt_read_path, 'r') as f:
        all_words = f.read()
        all_words_set = set(all_words.split('\n'))

    five_letter_word_set = {word for word in all_words_set if len(word) == 5}
    return five_letter_word_set
    

def letter_ban(existing_word_set: set[str], usr_input: str) -> set[str]:
    """
    Ban letters not in word (for GREY letters)
    """

    usr_input = str(usr_input)  # input sanitization
    letters = set(usr_input)  # split str

    new_set = existing_word_set.copy()

    for letter in letters:
        new_set = {word for word in new_set if word.find(letter)==-1}
    
    print(f'Words removed after filtering: {len(existing_word_set)-len(new_set)}')
    return new_set


def word_contains_letters_not_in_idxs(existing_word_set: set[str], usr_input: str, not_in_idxs: list[int]) -> set[str]:
    """
    Letter in word, but not in the given position (for YELLOW letters)
    """

    usr_input = str(usr_input)  # input sanitization
    letters = dict(zip(usr_input, not_in_idxs))  # split str

    new_set = existing_word_set.copy()
    for letter in letters:
        for word in existing_word_set:
            match_set = set([match.start() for match in re.finditer(letter, word)])

            if len(match_set) == 0:
                # word doesn't contain letter (but it should) -> discard word
                new_set.discard(word)
            elif letters[letter] in match_set:
                # letter not where it's supposed to be -> discard word
                new_set.discard(word)
    
    print(f'Words removed after filtering: {len(existing_word_set)-len(new_set)}')
    return new_set


def word_contains_letters_in_idxs(existing_word_set: set[str], usr_input: str, in_idxs: list[int]) -> set[str]:
    """
    Correct letter and position found (for GREEN letters)
    """

    usr_input = str(usr_input)  # input sanitization
    letters = dict(zip(usr_input, in_idxs))  # split str

    new_set = existing_word_set.copy()
    for letter in letters:
        for word in existing_word_set:
            match_set = set([match.start() for match in re.finditer(letter, word)])

            if len(match_set) == 0:
                # word doesn't contain letter (but it should) -> discard word
                new_set.discard(word)
            elif letters[letter] not in match_set:
                # letter not where it's supposed to be -> discard word
                new_set.discard(word)
    
    print(f'Words removed after filtering: {len(existing_word_set)-len(new_set)}')
    return new_set


def diverse_words(existing_word_set: set[str]) -> dict[str, int]:
    """
    Output a dict where the words with the most diversity (most different letters per word) are listed first
    """
    # This function could probably be written better but for the purposes of this project its not that important
    best_words = {word:len(set(word)) for word in existing_word_set}
    best_words = sorted(best_words, key=best_words.get, reverse=True)  # pylance oof as well
    best_words = {word:len(set(word)) for word in best_words}
    return best_words


def test() -> None:
    """
    Just a testing function\n
    (wordle word was 'PETAL')
    """

    full_word_path: str = get_full_en_word_txt(PATH_ASSETS)
    flw_set = get_five_word_set(full_word_path, PATH_ASSETS)

    # print(flw_set, len(flw_set), sep='\n')

    print('According to Google, the best words to start Wordle include those that contain the most common letters, such as vowels (A, E, I, O, U) and common consonants (R, S, T). Highly recommended starting words include CRANE, SLATE, and TRACE')
    
    ## I opened with TRACE
    fs = letter_ban(flw_set, 'rc')
    fs = word_contains_letters_not_in_idxs(fs, 'tae', [0,2,4])
    ## ABETS
    fs = letter_ban(fs, 'bs')
    fs = word_contains_letters_not_in_idxs(fs, 'aet', [0,2,3])
    ## METAL
    fs = letter_ban(fs, 'm')
    fs = word_contains_letters_in_idxs(fs, 'etal', [1,2,3,4])
    print(diverse_words(fs))
    ## PETAL - GG


if __name__ == '__main__':
    test()