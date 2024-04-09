class Config:

    #N
    #the size express as number of real block
    REAL_BLOCKS= 2**2**20

    #Scalar to expand real_block with dummy block
    SC = 2

    #the physical ORAM tree needs roughly 2N to 4N
    #Total number of slots that bucket reserved for real and dummy data
    SLOTS_NUMBER=SC*N

    #Number of children for nodes
    CHILD_FOR_BUCKET=2

    #Depth of the three ORAM
    TREE_HEIGHT = math.ceil(math.log(N,CHILD_FOR_BUCKET))

    #Total bucket in the tree
    BUCKET_NUMBER=sum(CHILD_FOR_BUCKT ** i for in in range(HEIGTH+1))

    #Bucket size in total slots hold
    BUCKET_SIZE=SLOTS_NUMBER/BUKET_NUMBER

    #Z
    #Reserved slots for real data each bucket
    MAXIMUN_REAL_BLOCKS= BUCKET_SIZE/SC

    #S
    #Reserved slots for dummy data each bucket
    MAXIMUN_DUMMY_BLOCKS=BUCKET_SIZE-MAXIMUN_REAL_BLOCK

    #Byte len of data
    BLOCK_DATA_LENGTH = 8

    #Evic frequency
    EVIC_RATE =

    #Stash capacity in number of block
    STASH_SIZE=MAXIMUN_DUMMY_BLOCKS*(HEIGHT+1)







