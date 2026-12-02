'''Semantic Similarity: starter code

Author: Michael Guerzhoy. Last modified: Nov. 20, 2023.
'''



## Helper Functions
def norm(vec):
    '''Return the norm of a vector stored as a dictionary, as
    described in the handout for Project 3.
    '''

    sum_of_squares = 0.0
    for x in vec:
        sum_of_squares += vec[x] * vec[x]

    return sum_of_squares**0.5

def dot(vec1, vec2): 
    '''
    Return the dot product of two vectors, based on the key values present 
    within each dictionary. 
    '''
    dotResult = 0 
    for key in vec1.keys(): 
        if key in vec2: 
            dotResult += vec1[key]*vec2[key]
    return dotResult

# Wrapper function just to clean up code
def incrementNestedDictEntry(d, word1,word2,value): 
    """
    Helper function for Semantic Descriptor Dictionaries. Takes a SDD d, finds word vector (word1), then increments word dimension (word2) by value.   
    """
    if word1 not in d: 
        d[word1] = {} #initialize empty dictionary 

    if word2 not in d[word1]: 
        d[word1][word2] = value 
    else: 
        d[word1][word2] += value 

def normalizeText(text): 
    sentenceSeparators = [".", "!", "?"]
    removeSymbols = ["\"", "“", "”", "-", "--", ",", ":", ";"]
    substitution = "œ" #arbitrary rare value 
    output = text

    for symbol in removeSymbols: # Replace Symbols which are unecessary...
        output = output.replace(symbol," ")

    for separator in sentenceSeparators: #Replace punctuation marks with chosen substitution signal. 
        output = output.replace(separator, substitution)
    return output #normalizes text with this substitution operator

def fetchWord(query, dictionary,failValue=None): 
    if query not in dictionary: # if vector does not exist
        return failValue
    elif not dictionary[query]: # if dictionary is empty
        return failValue
    else:  #else, vector does exist 
        return dictionary[query]

## Actual Functions 
def cosine_similarity(vec1, vec2):
    """
    Returns the cosine similarity, defined by (vec1 dot vec2 )/(|vec1 * |vec2|)
    """ 
    
    return (dot(vec1,vec2)/(norm(vec1)*norm(vec2)))



def build_semantic_descriptors(sentences):
    # Expects sentences to be some list [["i", "am", "a", "sick", "man"],["i", "am", "a", "spiteful", "man"],["i", "am", "an", "unattractive", "man"],...] 
    
    semDescDict = {} 

    for sentence in sentences: # Go through all sentences present... 
        trimmedWordList = []

        # Process list for purely unique words
        # Technically also O(n^2?)
        for word in sentence: 
            if word not in trimmedWordList: 
                trimmedWordList.append(word) 

        # Then iterate through list and process accordingly
        # Naiive O(n^2) implementation
        for uniqueWord in trimmedWordList: 
            for otherWord in trimmedWordList: 
                if otherWord == uniqueWord: 
                    continue 
                else: 
                    incrementNestedDictEntry(semDescDict,uniqueWord,otherWord,1) #Increment in one direction. 
                   # incrementNestedDictEntry(semDescDict,otherWord,uniqueWord,1) #The parity in the other way also exists. 
         #   trimmedWordList.remove(uniqueWord) #Trim word, as we checked it with respects to all other words already.
    return semDescDict


def build_semantic_descriptors_from_files(filenames):
    sentences=[]
    
    for filename in filenames: 
        fileText = ""
        sentence_master_buffer = []

        with open(filename,"r",encoding="utf-8",newline="") as file: 
            
            fileText = " ".join(file.read().lower().splitlines()) #read file as one big string lowercase
            processedFileText = normalizeText(fileText) #normalize text into segments which can be split 
            sentence_master_buffer.extend(processedFileText.split("œ")) # Splits Sentence into strings of sentences 

            for sentence in sentence_master_buffer: #for every sentence string 
                
                processedSentence = sentence.split(" ") #Split the string with re

                while "" in processedSentence: 
                    processedSentence.remove("")
                if processedSentence == [] or processedSentence == ['']: 
                    continue
                sentences.append(processedSentence)
    return build_semantic_descriptors(sentences)


            
        

def most_similar_word(word, choices, semantic_descriptors, similarity_fn):
    """
    Takes in an input string word, a list of strings choices, 
    and a dictionary of semantic identifiers, and returns choices with largest similarity.
    """
    wordVector = fetchWord(word,semantic_descriptors) #fetch the vector corresponding to the word. 


    bestChoice = ""
    bestScore = -1000000 #arbitrarily low
    for choiceIndex in range(len(choices)): 
        choiceVector = fetchWord(choices[choiceIndex],semantic_descriptors)

        if not wordVector or not choiceVector: #Checking if either of these are Nonetype vectors -> falsy
            score = -1
        else: #if both vectors exist
            score = similarity_fn(wordVector,choiceVector) #using any arbitrary similarity function of style [vec1, vec2]

        # comparing scores now 
        # low bestScore over score = -1 ensures that even if no solution exists, first answer is chosen (satisfying requiremetns) 
        if score > bestScore: #
            bestScore = score 
            bestChoice = choices[choiceIndex]
    return bestChoice


    pass

def run_similarity_test(filename, semantic_descriptors, similarity_fn):

    questions = []
    score = 0
    
    with open(filename,"r",encoding="utf-8",newline="") as file:
        text = file.read().lower().splitlines() #split into lines
        for line in text: # for each text line
            questions.append(line.split(" "))

    
    for question in questions: 
        prompt = question[0]
        actualAnswer = question[1]
        choices = question[2:] #all remaining words are choices 

        aiAnswer = most_similar_word(prompt,choices,semantic_descriptors,similarity_fn)
        if aiAnswer == actualAnswer: 
            score += 1

    return (score/len(questions))*100

if __name__ == "__main__": 
    files = ["wp.txt", "sw.txt", "hhgttg.txt"]
    semanticDescriptors = build_semantic_descriptors_from_files(files)
    score = run_similarity_test("test.txt",semanticDescriptors,cosine_similarity)
    print(f"{score}% of the guesses were correct.")
    #semanticDescriptors = build_semantic_descriptors_from_files(["testfile.txt"])

