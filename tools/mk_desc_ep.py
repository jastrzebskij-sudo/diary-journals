# usage: mk_desc_ep.py 2  -> description-EN/PL.txt for Final/Episode-NN (chapters auto-picked from the native SRTs). Episode 2 only for now.
import re,sys,glob,io
EP=int(sys.argv[1]); NN="%02d"%EP; P=r"D:\Claude\Projects\Diary"; F=glob.glob(f"{P}\\Episodes\\{NN}-*\\FINAL")[0]
def cues(lang):
    t=open(f"{F}\\subtitles\\Episode-{NN}_{lang.upper()}-video.{lang}.srt",encoding="utf-8").read().strip().split("\n\n"); out=[]
    for b in t:
        l=b.split("\n"); h,m,s=re.match(r"(\d+):(\d+):(\d+)",l[1]).groups(); out.append((int(h)*3600+int(m)*60+int(s)," ".join(l[2:])))
    return out
def first(cs,pat,after=0):
    for i,(t,x) in enumerate(cs):
        if t>=after and re.match(pat,x): return i
    raise SystemExit("no match "+pat)
def mmss(t): return f"{t//60}:{t%60:02d}"
cE=cues("en"); cP=cues("pl")
iE=lambda p:cE[first(cE,p)][0]
iP=lambda p:cP[first(cP,p)][0]
photoP=cP[first(cP,r"Stoją od lewej kpr\. Walczak")-1][0]
chE=[(0,"Opening: the League of Nations expels Soviet Russia, 14 December 1939"),(iE(r"December 15"),"December 1939: the first entries"),(iE(r"December 23"),"Christmas Eve, 23 December 1939"),(iE(r"January 1, 1940"),"New Year, 1 January 1940"),(iE(r"Photo: From our stay"),"Photographs from our stay in Coëtquidan"),(iE(r"January 7, 1940"),"7 January 1940"),(iE(r"January 14, 1940"),"14 January 1940 and the nativity-play photographs"),(iE(r"January 16, 1940"),"16–29 January 1940")]
chP=[(0,"Początek: Liga Narodów wyklucza ZSRR, 14 grudnia 1939"),(next(t for t,x in cP if t>=45),"Grudzień 1939: pierwsze wpisy"),(iP(r"23 XII"),"Wigilia, 23 grudnia 1939"),(iP(r"1 I 1940|1\.I\.? ?1940|1 I\b|1\.I\b"),"Nowy Rok, 1 stycznia 1940"),(photoP,"Fotografie z pobytu w Coëtquidan"),(iP(r"7 I\b|7\.I\b"),"7 stycznia 1940"),(iP(r"14 I\b|14\.I\b"),"14 stycznia 1940 i zdjęcia z jasełek"),(iP(r"16 I\b|16\.I\b"),"16–29 stycznia 1940")]
tail_en="""
About this video
The narrator's voice and the animated portrait of Stefan are AI-generated: a synthetic voice reads the diary, and the portrait is animated from a photograph of him. The English narration is deliberately spoken with a Polish accent. Subtitles are provided in English and Polish. Archival images are used as illustrations of the places and events described and are credited below. This is a non-commercial family history project.

Rights
All rights to the journal materials and accompanying photographs are reserved and belong to the descendants of Stefan Pisulewski. Archival images, footage and music from other sources remain under the terms stated in their credits below.

Credits
Photographs: photographs and clippings from Stefan Pisulewski's notebook; archival images as credited on screen (to be completed before publishing).
Opening: Guardian (London), 15 December 1939; radio talk by David H. Popper, Foreign Policy Association, 17 December 1939 (Gordon Skene Sound Collection, via Past Daily).

Diary of Stefan Pisulewski, 1939-1942.
"""
tail_pl="""
O tym filmie
Głos lektora i animowany portret Stefana są wygenerowane przez sztuczną inteligencję: syntetyczny głos czyta pamiętnik, a portret został ożywiony na podstawie jego fotografii. Napisy dostępne są po polsku i po angielsku. Archiwalne zdjęcia i nagrania są użyte jako ilustracje opisywanych miejsc i wydarzeń i podane poniżej. To niekomercyjny projekt rodzinny.

Prawa autorskie
Wszelkie prawa do materiałów z pamiętnika i towarzyszących mu fotografii są zastrzeżone i należą do potomków Stefana Pisulewskiego. Archiwalne zdjęcia, nagrania filmowe i muzyka pochodzące z innych źródeł podlegają warunkom wskazanym w źródłach poniżej.

Źródła
Fotografie: fotografie i wycinki z zeszytu Stefana Pisulewskiego; zdjęcia archiwalne wg opisów na ekranie (do uzupełnienia przed publikacją).
Początek: The Guardian (Londyn), 15 grudnia 1939; audycja radiowa Davida H. Poppera, Foreign Policy Association, 17 grudnia 1939 (Gordon Skene Sound Collection, za Past Daily).

Pamiętnik Stefana Pisulewskiego, 1939-1942.
"""
en=f"""Stefan's Diary, Episode 2: Winter Quarters (15 December 1939 – 29 January 1940)

My grandfather, Corporal Stefan Pisulewski, kept a diary through the Second World War. This series reads it aloud, one episode at a time, alongside the pages he wrote.

Episode 2 begins with Stefan's first daily entry, on 15 December 1939, at the Polish army camp at Coëtquidan in France, and runs through 29 January 1940. It covers the weeks of camp life: the Christmas Eve nativity play and supper, New Year, photographs of Stefan and his comrades, and the winter routine, day by day, as he wrote it.

The text is Stefan's own, read from his handwritten notebooks. This English version is a translation of the Polish original. A Polish-language version of this episode is also available.

Chapters
"""+"\n".join(f"{mmss(t)} {n}" for t,n in chE)+"\n"+tail_en
pl=f"""Pamiętnik Stefana, odcinek 2: Zimowe kwatery (15 grudnia 1939 – 29 stycznia 1940)

Mój dziadek, kapral Stefan Pisulewski, prowadził pamiętnik przez całą II wojnę światową. Ta seria czyta go na głos, odcinek po odcinku, razem ze stronami, które zapisał.

Odcinek 2 zaczyna się pierwszym codziennym wpisem Stefana z 15 grudnia 1939 roku w obozie Wojska Polskiego w Coëtquidan we Francji i trwa do 29 stycznia 1940 roku. Obejmuje tygodnie obozowego życia: jasełka i wigilię, Nowy Rok, fotografie Stefana i jego towarzyszy oraz zimową rutynę, dzień po dniu, tak jak ją zapisał.

Tekst jest autentycznym tekstem Stefana, czytanym z jego odręcznych zeszytów. Dostępna jest także wersja tego odcinka w języku angielskim.

Rozdziały
"""+"\n".join(f"{mmss(t)} {n}" for t,n in chP)+"\n"+tail_pl
open(f"{F}\\description-EN.txt","w",encoding="utf-8",newline="\n").write(en)
open(f"{F}\\description-PL.txt","w",encoding="utf-8",newline="\n").write(pl)
print(en.split("Chapters")[1].split("About")[0]); print(pl.split("Rozdziały")[1].split("O tym")[0])