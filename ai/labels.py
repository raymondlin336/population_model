"""Our rules for turning the AI's numbers into a type of building. The AI is never told these; it only gives shares of floor space and a number of homes."""
MIXED=20       # percent. Mixed: at least this share is homes, and at least this share is shops, offices or institutions (about one floor in five)
HOUSE=4        # homes per address. Joined houses are one building, so the limit counts per address, not per building
BIG=(15,1500)  # metres high, m2 of floor. Above either, a building is a house only if it has HOUSE homes or fewer in all
def use(shares,homes,addresses,height,floor):
    work=sum(shares[1:4])
    if shares[0]>=MIXED and work>=MIXED: return 'mixed'
    m=max(range(5),key=lambda k:shares[k])
    if m: return ('shop','office','institution','other')[m-1]
    small=height<=BIG[0] and floor<=BIG[1]
    return 'house' if homes<=HOUSE or small and homes/max(1,addresses)<=HOUSE else 'apartment'
def group(u): return 'business or mixed' if u in('mixed','shop','office') else u # the records do not always tell business and mixed apart
