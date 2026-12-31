"""Números e medidas por extenso em português."""
from decimal import Decimal, ROUND_HALF_UP

UNITS=["zero","um","dois","três","quatro","cinco","seis","sete","oito","nove",
       "dez","onze","doze","treze","quatorze","quinze","dezesseis","dezessete","dezoito","dezenove"]
TENS=["","","vinte","trinta","quarenta","cinquenta","sessenta","setenta","oitenta","noventa"]
HUNDREDS=["","cento","duzentos","trezentos","quatrocentos","quinhentos","seiscentos","setecentos","oitocentos","novecentos"]

def integer_words(n):
    if n<0 or n>=10**15:
        raise ValueError("Número fora do intervalo suportado.")
    if n<20: return UNITS[n]
    if n<100: return TENS[n//10]+(" e "+UNITS[n%10] if n%10 else "")
    if n==100: return "cem"
    if n<1000: return HUNDREDS[n//100]+(" e "+integer_words(n%100) if n%100 else "")
    for unit,singular,plural in [(10**12,"trilhão","trilhões"),(10**9,"bilhão","bilhões"),
                                 (10**6,"milhão","milhões"),(1000,"mil","mil")]:
        if n>=unit:
            q,r=divmod(n,unit)
            head="mil" if unit==1000 and q==1 else integer_words(q)+" "+(singular if q==1 else plural)
            if not r: return head
            join=" e " if r<100 or r%100==0 else " "
            return head+join+integer_words(r)
    raise ValueError("Número inválido.")

def hundredths(value):
    return int((Decimal(str(value))*100).quantize(Decimal("1"),rounding=ROUND_HALF_UP))

def distance_words(value):
    cents=hundredths(value)
    if cents<0: raise ValueError("Distância negativa.")
    m,cm=divmod(cents,100)
    parts=[]
    if m: parts.append(integer_words(m)+(" metro" if m==1 else " metros"))
    if cm: parts.append(integer_words(cm)+(" centímetro" if cm==1 else " centímetros"))
    return " e ".join(parts) or "zero metros"

def area_words(value):
    cents=hundredths(value)
    if cents<0: raise ValueError("Área negativa.")
    m,frac=divmod(cents,100)
    parts=[]
    if m: parts.append(integer_words(m)+(" metro quadrado" if m==1 else " metros quadrados"))
    if frac: parts.append(integer_words(frac)+(" centésimo de metro quadrado" if frac==1 else " centésimos de metro quadrado"))
    return " e ".join(parts) or "zero metros quadrados"
