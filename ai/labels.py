"""Our rules for turning the AI's numbers into a type of building. The AI is never told these; it only gives shares of floor space and a number of homes."""
MIXED=20       # percent. Mixed: at least this share is homes, and at least this share is shops, offices or institutions (about one floor in five)
HOUSE=4        # homes per address. Joined houses are one building, so the limit counts per address, not per building
WORK=5         # jobs. A building that is mostly "other" space but has this many jobs is a workplace, such as a plant or depot, not a garage (0.0.2)
WIDER=1.65     # the AI's ranges were too narrow, so each side is stretched by this much (0.0.2)
CROWDED=45     # m2 of floor per counted home. Below this the record may cover another building too (0.0.2)
BIG=(15,1500)  # metres high, m2 of floor. Above either, a building is a house only if it has HOUSE homes or fewer in all
def use(shares,homes,addresses,height,floor,jobs=0):
    work=sum(shares[1:4])
    if shares[0]>=MIXED and work>=MIXED: return 'mixed'
    m=max(range(5),key=lambda k:shares[k])
    if m==4 and jobs>=WORK: return 'industry'
    if m: return ('shop','office','institution','other')[m-1]
    small=height<=BIG[0] and floor<=BIG[1]
    return 'house' if homes<=HOUSE or small and homes/max(1,addresses)<=HOUSE else 'apartment'
def group(u): return 'business or mixed' if u in('mixed','shop','office','industry','business') else u # the records do not always tell business and mixed apart
def wider(homes,low,high):
    """The range we show. Rounded to whole homes; never below 1 if the AI was sure there is a home."""
    return max(round(homes-WIDER*(homes-low)),1 if low>=1 else 0),round(homes+WIDER*(high-homes))
def record(k,clue,addresses,height):
    """Main use on record, named the way we name the AI's answers, and why if that changed it. k: row of baseline/known.json."""
    if k['use']=='apartment' and height<12:
        if k['use_source']=='community housing' and k['homes'] and k['homes']/max(1,addresses)<=HOUSE: return 'house','townhouse'
        if k['use_source']=='building permits' and (clue['biz'] or clue['lic']): return 'mixed','business'
    return k['use'],None
