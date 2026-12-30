"""What happens in the Book of Mormon timeline. The build sorts events by date.

E(id, when, t, people, kind, title, text, quote=None, foretells=())

when    how the book dates the event:
          L55      55 years after Lehi left Jerusalem
          J5       year 5 of the reign of the judges (J1-14 for a span)
          S34      year 34 from the sign of Christ's birth
          "text"   no year is given; the text is shown as written
        A trailing "?" means the year is worked out from nearby dates.
t       years since Lehi left Jerusalem, used to place and sort the event.
        None derives it from `when`. Negative values are Jaredite and only
        give an order, not a date.
people  J Jaredites, M Mulekites, N Nephites, Z Zeniff's colony, L Lamanites
kind    journey, war, rule, word, records, secret, christ
text    own words. [[phrase|Alma 2:29]] links the phrase to that verse.
sure    marks a text date that the book does pin to a year.
quote   (reference, exact words from that verse); the build checks them.
foretells / later   ids of events that fulfil this one, or pick up its thread.
"""

EVENTS = []


def E(id, when, t, people, kind, title, text, quote=None, foretells=(),
      later=(), sure=False):
    EVENTS.append(dict(id=id, when=when, t=t, people=people, kind=kind,
                       title=title, text=text, quote=quote,
                       foretells=list(foretells), later=list(later),
                       sure=sure))


# ---------------------------------------------------------------- Jaredites
E("tower", "The great tower", -1000, "J", "journey",
  "Jared's people leave the tower",
  "When the languages are confounded, [[Jared, his brother and their families|Ether 1:33]] keep theirs and are led away. They reach the sea and [[camp on its shore for four years|Ether 2:13]].")
E("finger", "Before the crossing", -960, "J", "christ",
  "The brother of Jared sees the Lord",
  "Eight barges are ready but have [[no light inside|Ether 2:22]]. The brother of Jared melts [[sixteen small stones|Ether 3:1]] out of rock and asks the Lord to touch them. He [[sees the finger|Ether 3:6]], then [[the Lord himself|Ether 3:13]], and is told to [[write it down and seal it up|Ether 3:27]].",
  ("Ether 3:6", "the Lord stretched forth his hand and touched the stones one by one with his finger"))
E("barges", "The crossing", -930, "J", "journey",
  "344 days on the water",
  "Wind drives the barges, often [[buried in the sea|Ether 6:6]], for [[344 days|Ether 6:11]]. On landing they [[bow down and weep for joy|Ether 6:12]].")
E("orihah", "Orihah becomes king", -880, "J", "rule",
  "The Jaredites ask for a king",
  "The brother of Jared warns that a king [[leads into captivity|Ether 6:23]], but Jared lets the people choose. Every son refuses except one, and [[Orihah is anointed|Ether 6:27]].",
  ("Ether 6:23", "Surely this thing leadeth into captivity"), ["kib"])
E("kib", "Reign of Kib", -820, "J", "rule",
  "The first captive king",
  "Corihor rebels at 32 and [[takes his father Kib captive|Ether 7:5]], as the brother of Jared had said would happen. His brother Shule makes [[steel swords from the hill Ephraim|Ether 7:9]] and wins the kingdom back, but it later [[splits in two|Ether 7:20]] for a time.")
E("akish", "Reign of Omer", -740, "J", "secret",
  "Akish and the secret oaths",
  "To get his throne back, Jared son of Omer follows [[his daughter's plan|Ether 8:10]]: she dances for Akish, and the price of marrying her is [[King Omer's head|Ether 8:12]]. Akish binds his kin with [[oaths handed down from Cain|Ether 8:15]]. Omer, [[warned in a dream|Ether 9:3]], escapes. Akish then has [[Jared killed on his throne|Ether 9:5]], and war with his own sons leaves [[only thirty alive|Ether 9:12]] besides those who fled with Omer.")
E("emer", "Reign of Emer", -650, "J", "rule",
  "Emer's long prosperity",
  "In [[62 years|Ether 9:16]] the people grow rich in grain, silk and gold, with [[horses, elephants, cureloms and cumoms|Ether 9:19]]. Emer lives to [[see the Son of Righteousness|Ether 9:22]].")
E("serpents", "Reign of Heth", -560, "J", "word",
  "Famine and poisonous serpents",
  "Heth [[kills his father|Ether 9:27]] for the throne and has the [[prophets thrown into pits|Ether 9:29]]. Rain stops, and [[serpents drive the flocks south|Ether 9:31]] and close the way behind them. When the people humble themselves, [[rain returns|Ether 9:35]].")
E("riplakish", "Reign of Riplakish", -480, "J", "rule",
  "Taxes, prisons and a revolt",
  "Riplakish builds a [[beautiful throne and many prisons|Ether 10:6]] and jails whoever cannot pay his taxes. After 42 years [[the people kill him|Ether 10:8]] and drive out his family. His descendant Morianton later retakes power and [[eases the burden|Ether 10:10]].")
E("lib", "Reign of Lib", -390, "J", "rule",
  "A great city by the narrow neck",
  "The serpents are destroyed, and Lib's people [[hunt in the land southward|Ether 10:19]] but keep it wild. They build [[a great city by the narrow neck of land|Ether 10:20]] and trade in metals, cloth and tools.",
  ("Ether 10:28", "never could be a people more blessed than were they"))
E("captive-line", "Hearthom to Com", -300, "J", "secret",
  "Five generations in captivity",
  "Hearthom loses the kingdom after 24 years, and [[his line lives in captivity|Ether 10:31]] until Com wins it back. In Com's day [[robbers revive the old oaths|Ether 10:33]]. He [[shelters the prophets|Ether 11:2]] who warn of destruction, but his son Shiblom's brother [[has them put to death|Ether 11:5]].")
E("another-people", "Reigns of Ethem to Coriantor", -210, "J", "word",
  "Prophets warn of another people",
  "Under Ethem, prophets say the people will be [[swept from the earth|Ether 11:12]]. In the days of the captive Coriantor they add that God will [[bring another people to own the land|Ether 11:21]]. Coriantor's son is [[Ether|Ether 11:23]].",
  None, ["landing"])

# ------------------------------------------------------------- Lehi's family
E("lehi-called", "First year of King Zedekiah", 0, "NL", "word",
  "Lehi warns Jerusalem",
  "In [[the first year of Zedekiah's reign|1 Nephi 1:4]], Lehi sees a vision, preaches that Jerusalem will fall, and is [[mocked and threatened|1 Nephi 1:20]]. He [[leaves with his family and tents|1 Nephi 2:4]]. The book's first calendar starts here.",
  sure=True)
E("brass-plates", "In the first camp", 0.4, "NL", "records",
  "Nephi gets the brass plates",
  "Lehi's sons go back for [[Laban's record of the Jews|1 Nephi 3:3]]. After two failed tries Nephi [[kills Laban with his own sword|1 Nephi 4:18]]. The plates hold [[the five books of Moses|1 Nephi 5:11]], the prophets down to Zedekiah, and [[Lehi's own family line|1 Nephi 5:14]] back to Joseph. Both plates and sword stay with the record keepers.")
E("ishmael", "In the first camp", 0.7, "NL", "journey",
  "Ishmael's family joins them",
  "The sons return once more, this time for [[Ishmael and his household|1 Nephi 7:2]], so that the families can marry.")
E("tree", "In the first camp", 1, "NL", "word",
  "The tree, the rod and the building",
  "Lehi dreams of [[a tree whose fruit makes one happy|1 Nephi 8:10]] and fears for Laman and Lemuel. He also says a Messiah will come [[600 years after they left Jerusalem|1 Nephi 10:4]]. Nephi asks to see the dream for himself and is shown [[Christ among his descendants|1 Nephi 12:6]] and [[their defeat by his brothers' descendants|1 Nephi 12:19]].",
  ("1 Nephi 10:4", "Yea, even six hundred years from the time that my father left Jerusalem"),
  ["birth-sign", "appears", "cumorah"])
E("liahona", "In the wilderness", 1.6, "NL", "journey",
  "A brass ball points the way",
  "Lehi finds [[a ball of fine brass|1 Nephi 16:10]] at his tent door, with a spindle that points the way. Nephi [[breaks his steel bow|1 Nephi 16:18]], and hunger turns nearly everyone to complaint. Ishmael dies and is [[buried at Nahom|1 Nephi 16:34]].")
E("bountiful", "L8", None, "NL", "journey",
  "Bountiful, and a ship to build",
  "After [[eight years in the wilderness|1 Nephi 17:4]] they reach the coast and call it [[Bountiful|1 Nephi 17:5]]. There Nephi is told to [[build a ship|1 Nephi 17:8]].")
E("landing", "L10?", None, "NL", "journey",
  "Across the sea to the promised land",
  "On the voyage Laman and Lemuel [[tie Nephi up|1 Nephi 18:11]], the compass stops, and a storm drives them back [[for four days|1 Nephi 18:15]] until they let him go. After many days they [[land and plant their seeds|1 Nephi 18:23]]. Nephi starts [[the first set of plates|1 Nephi 19:1]].")
E("mulek", "L11?", None, "M", "journey",
  "Jerusalem falls and Mulek escapes",
  "A second group leaves Jerusalem [[when Zedekiah is carried captive to Babylon|Omni 1:15]]. With them is [[Mulek, the one son of Zedekiah not killed|Helaman 8:21]]. The Lord brings [[Mulek into the land north and Lehi into the land south|Helaman 6:10]]. They [[bring no records|Omni 1:17]]. The Bible gives Zedekiah eleven years as king, which sets this date.")
E("ether-warning", "Reign of Coriantumr", 11.4, "J", "word",
  "Ether warns Coriantumr",
  "Ether preaches [[from morning until sundown|Ether 12:3]] and is driven out to [[live in the hollow of a rock|Ether 13:13]], where he writes by night what he sees. He tells Coriantumr to repent, or he will [[live to see another people take the land|Ether 13:21]] and be buried by them. The book gives no year for this. It belongs near here only because Coriantumr later meets Mulek's people.",
  None, ["last-two", "coriantumr-guest"])
E("jaredite-war", "Reign of Coriantumr", 11.8, "J", "war",
  "War takes the whole land",
  "Shared, his brother Gilead, and Lib each fight Coriantumr for the throne. Then [[Shiz, Lib's brother|Ether 14:17]], burns cities as he comes. The dead lie [[unburied across the land|Ether 14:22]]. With [[nearly two million already slain|Ether 15:2]], Coriantumr offers to give up the kingdom. Shiz will accept only [[his life|Ether 15:5]].",
  ("Ether 14:18", "Who can stand before the army of Shiz? Behold, he sweepeth the earth before him!"))
E("last-two", "Reign of Coriantumr", 12.4, "J", "war",
  "The last two Jaredites",
  "Both sides spend [[four years gathering everyone|Ether 15:14]], children included, near [[the hill Ramah, where Mormon would later hide his records|Ether 15:11]]. The count falls day by day: [[52 against 69|Ether 15:23]], [[27 against 32|Ether 15:25]], then two. Coriantumr [[beheads Shiz|Ether 15:30]] and collapses. Ether [[finishes his record and hides it|Ether 15:33]] where Limhi's people will find it.",
  later=["bones"])
E("coriantumr-guest", "Some time after Mulek's people land", 14, "JM", "journey",
  "Coriantumr's last nine months",
  "Mulek's people find [[Coriantumr, who lives with them for nine moons|Omni 1:21]]. It is the one meeting between the two histories, and we know of it only from [[a carved stone|Omni 1:20]] that King Mosiah reads generations later.")
E("lehi-dies", "Between 10 and 30 years after Lehi left", 15, "NL", "word",
  "Lehi blesses his children and dies",
  "Lehi has seen in vision that [[Jerusalem is destroyed|2 Nephi 1:4]]. He counsels each of his children in turn, then [[dies and is buried|2 Nephi 4:12]].")

# ------------------------------------------------- Nephites before the kings
E("separation", "Between 10 and 30 years after Lehi left", 17, "NL", "journey",
  "The family splits in two",
  "Laman and Lemuel plan to kill Nephi, and he is [[warned to leave|2 Nephi 5:5]]. [[Sam, Zoram, Jacob, Joseph, his sisters and others|2 Nephi 5:6]] go with him and settle a place they [[call Nephi|2 Nephi 5:8]]. From here there are two peoples. Nephi copies [[Laban's sword|2 Nephi 5:14]] to arm his own and builds [[a temple like Solomon's|2 Nephi 5:16]].")
E("small-plates", "L30", None, "N", "records",
  "Nephi begins the small plates",
  "Thirty years out, Nephi is told to [[make other plates|2 Nephi 5:30]] for the things of God. The history of kings and wars stays on [[the first set|2 Nephi 5:33]]. By year 40 there have [[already been wars with his brothers|2 Nephi 5:34]].")
E("jacob", "L55", None, "N", "records",
  "Nephi dies and Jacob keeps the plates",
  "Nephi hands [[the small plates|Jacob 1:1]] to his brother Jacob and [[anoints a king|Jacob 1:9]]. Later kings all [[take the name Nephi|Jacob 1:11]]. Jacob preaches at the temple against [[pride in riches|Jacob 2:13]] and against taking many wives.")
E("sherem", "Some years later", 70, "N", "word",
  "Sherem asks for a sign",
  "Sherem teaches that [[there will be no Christ|Jacob 7:2]] and demands a sign. [[He is struck down|Jacob 7:15]], takes back what he taught, and [[dies|Jacob 7:20]].")
E("enos", "L179", None, "N", "word",
  "Enos prays all day and into the night",
  "Enos goes to hunt and instead [[prays until his guilt is swept away|Enos 1:6]]. He then prays for the Nephites, and for the Lamanites, and is promised that the records will [[one day reach the Lamanites|Enos 1:16]]. He writes this as an old man, [[179 years after Lehi left|Enos 1:25]].",
  ("Enos 1:4", "And my soul hungered"))
E("jarom", "L200", None, "N", "war",
  "A strict people behind walls",
  "The Nephites keep the law, grow rich, and [[begin to fortify their cities|Jarom 1:7]]. The Lamanites are [[far more numerous|Jarom 1:6]] and attack often. By [[238 years|Jarom 1:13]], when Jarom passes on the plates, there have been wars and divisions for much of the time.")
E("amaron", "L320", None, "N", "war",
  "The wicked part of the Nephites is destroyed",
  "Omni keeps the record until [[year 282|Omni 1:3]] and gives it one verse on war and peace. His son Amaron writes that by year 320 [[the more wicked part of the Nephites were destroyed|Omni 1:5]], and the righteous were [[spared|Omni 1:7]].")
E("zarahemla", "Reign of the first King Mosiah", 380, "NM", "journey",
  "Two peoples from Jerusalem meet",
  "Warned to flee, Mosiah [[leads those who will follow|Omni 1:12]] out of the land of Nephi. They come upon [[the people of Zarahemla|Omni 1:14]], Mulek's descendants, whose [[language has changed|Omni 1:17]] and who have forgotten their God. The two [[unite under Mosiah|Omni 1:19]], though the people of Zarahemla are [[the larger group|Mosiah 25:2]].")

# ------------------------------------------------------------ Zeniff's colony
E("zeniff", "Zeniff's second expedition", 400, "ZNL", "journey",
  "Zeniff goes back to the land of Nephi",
  "A first party to reclaim the old homeland fights among itself, and [[all but fifty die|Omni 1:28]]. Zeniff, once [[a spy who wanted a treaty with the Lamanites|Mosiah 9:2]], tries again. King Laman [[grants him the cities of Lehi-Nephi and Shilom|Mosiah 9:6]], meaning to [[put his people in bondage|Mosiah 9:10]] later.")
E("zeniff-war", "Year 13 of Zeniff's reign", 413, "ZL", "war",
  "The first attack on the colony",
  "After [[twelve quiet years|Mosiah 9:11]] the Lamanites raid the fields. In [[a day and a night|Mosiah 9:18]] the colony kills 3,043 and loses [[279|Mosiah 9:19]]. Then come [[22 years of peace|Mosiah 10:5]], a second victory, and Zeniff [[passes the throne to his son|Mosiah 10:22]].")
E("noah", "Reign of Noah", 438, "Z", "rule",
  "King Noah's fifth",
  "Noah replaces his father's priests, takes [[a fifth of everything|Mosiah 11:3]], and spends it on [[a palace|Mosiah 11:9]], [[a high tower|Mosiah 11:12]] and [[vineyards|Mosiah 11:15]].")
E("abinadi", "Reign of Noah", 451, "Z", "word",
  "Abinadi is burned",
  "Abinadi warns that the people will [[go into bondage|Mosiah 11:21]] unless they repent, and escapes. [[Two years later|Mosiah 12:1]] he comes back, adds that Noah's life will be [[like a garment in a furnace|Mosiah 12:3]], and is arrested. Noah nearly frees him, but [[the priests object|Mosiah 17:12]]. As he burns he says the priests' descendants will [[make others die the same way|Mosiah 17:15]].",
  ("Mosiah 17:10", "I will not recall my words, and they shall stand as a testimony against you"),
  ["noah-burned", "limhi-bondage", "amulon-seed"])
E("waters", "Reign of Noah", 452.5, "Z", "word",
  "Alma baptizes at the waters of Mormon",
  "One young priest, [[Alma, believes Abinadi|Mosiah 17:2]]. He hides, writes the words down and teaches in secret. At [[a spring in the borders of the land|Mosiah 18:5]] he baptizes [[about 204 people|Mosiah 18:16]]. When the king finds out, [[about 450|Mosiah 18:35]] escape with him into the wilderness.",
  ("Mosiah 18:9", "willing to mourn with those that mourn"))
E("helam", "Reign of Noah", 454, "Z", "journey",
  "Alma's people settle at Helam",
  "[[Eight days' journey|Mosiah 23:3]] into the wilderness they build [[a city called Helam|Mosiah 23:20]]. Alma refuses to be [[their king|Mosiah 23:7]].")
E("noah-burned", "End of Noah's reign", 455, "ZL", "war",
  "Noah abandons the families",
  "Gideon has chased Noah [[up his tower|Mosiah 19:5]] when a Lamanite army appears. Noah orders the men to [[leave their wives and children|Mosiah 19:11]] and run. Some stay, and are taken back as tribute-payers. Those who ran turn on Noah and [[burn him to death|Mosiah 19:20]]. His priests get away.")
E("limhi-bondage", "Reign of Limhi", 458, "ZL", "war",
  "Limhi's people in bondage",
  "Limhi rules under an oath to pay the Lamanites [[half of all they own|Mosiah 19:26]]. When Noah's priests [[carry off 24 Lamanite women|Mosiah 20:5]], Limhi's people are blamed and attacked until the truth comes out. The [[burdens grow heavier|Mosiah 21:3]], and [[three revolts fail|Mosiah 21:12]].")
E("bones", "Shortly before Ammon arrives", 478.5, "ZJ", "records",
  "Explorers find a land of bones",
  "Limhi sends [[43 people|Mosiah 8:7]] to find Zarahemla. They get lost and come upon [[a land covered with bones and ruins|Mosiah 8:8]]. They bring back [[24 gold plates|Mosiah 8:9]], breastplates, and [[swords eaten with rust|Mosiah 8:11]]. The plates are [[Ether's record|Ether 1:2]] of the Jaredites.",
  later=["translate"])

# ------------------------------------------------------- Benjamin and Mosiah
E("benjamin-wars", "Reign of King Benjamin", 460, "NL", "war",
  "Benjamin fights with Laban's sword",
  "Lamanite armies come down into Zarahemla. Benjamin fights them [[with his own arm and the sword of Laban|Words of Mormon 1:13]] and [[drives them out|Words of Mormon 1:14]]. Amaleki, who has no children, [[gives him the small plates|Omni 1:25]], so both sets of records are now kept together.")
E("benjamin-speech", "L476", None, "N", "rule",
  "Benjamin's tower and Mosiah's crown",
  "Benjamin calls everyone to the temple to name his son Mosiah king. The crowd is so large that he speaks from [[a tower|Mosiah 2:7]] and has [[copies written out|Mosiah 2:8]]. The people [[make a covenant|Mosiah 5:5]] and take [[the name of Christ|Mosiah 5:8]]. Mosiah is thirty, about [[476 years after Lehi left|Mosiah 6:4]]. Benjamin lives [[three more years|Mosiah 6:5]].",
  ("Mosiah 2:17", "when ye are in the service of your fellow beings ye are only in the service of your God"))
E("ammon-finds", "L479?", None, "NZ", "journey",
  "Ammon finds Limhi",
  "After three years of peace, Mosiah sends [[sixteen men|Mosiah 7:2]] to learn what became of Zeniff's colony. They wander [[forty days|Mosiah 7:4]] and are [[thrown in prison|Mosiah 7:7]] before Limhi learns who they are.")
E("limhi-escape", "L479?", 479.4, "ZNL", "journey",
  "Limhi's people slip away",
  "On Gideon's advice, the guards get [[an extra gift of wine|Mosiah 22:10]], and the whole colony [[leaves by night|Mosiah 22:11]]. Mosiah [[welcomes them, and takes in the 24 plates|Mosiah 22:14]].")
E("helam-bondage", "L480?", 479.7, "ZL", "rule",
  "Helam falls to Amulon",
  "The army chasing Limhi gets lost, finds [[Noah's runaway priests|Mosiah 23:31]], and then [[finds Alma's city|Mosiah 23:35]]. Amulon, chief of those priests, is put in charge and [[forbids prayer on pain of death|Mosiah 24:11]]. The people pray silently, and their loads are [[made light|Mosiah 24:15]].")
E("alma-arrives", "L480?", 480, "ZN", "journey",
  "Alma's people reach Zarahemla",
  "While [[the guards sleep deeply|Mosiah 24:19]], Alma's people leave, and twelve days after their first camp they [[arrive in Zarahemla|Mosiah 24:25]]. Both halves of the colony are home. Mosiah [[reads their records aloud|Mosiah 25:5]], everyone from Zarahemla is [[counted a Nephite|Mosiah 25:13]], and Alma founds [[seven churches|Mosiah 25:23]].")
E("angel", "Before the judges", 500, "N", "word",
  "An angel stops Alma the Younger",
  "Alma's son and [[four sons of King Mosiah|Mosiah 27:34]] are working to destroy the church when [[an angel stops them|Mosiah 27:11]]. Alma lies [[unable to speak or move|Mosiah 27:19]], then stands and says he has been [[born of the Spirit|Mosiah 27:24]]. He later tells his son Helaman [[what those three days were like|Alma 36:16]].")
E("translate", "Late in Mosiah's reign", 507, "NJ", "records",
  "Mosiah translates the Jaredite plates",
  "Using [[two stones set in a bow|Mosiah 28:13]], Mosiah translates the 24 plates. The story of [[a people destroyed|Mosiah 28:17]] makes his own people [[mourn, and glad to know it|Mosiah 28:18]]. He then gives [[all the records to Alma the Younger|Mosiah 28:20]].",
  later=["moroni-alone"])
E("judges", "L509", None, "N", "rule",
  "Judges instead of kings",
  "None of Mosiah's sons will be king, so he [[proposes judges|Mosiah 29:11]] chosen [[by the voice of the people|Mosiah 29:26]]. Alma the Younger is [[the first chief judge|Mosiah 29:42]]. Mosiah dies [[509 years after Lehi left|Mosiah 29:46]], and Alma's father [[dies at 82|Mosiah 29:45]]. A new calendar begins: [[the reign of the judges|Mosiah 29:44]].")

# ------------------------------------------------------------ Reign of judges
E("nehor", "J1", None, "N", "word",
  "Nehor kills Gideon",
  "Nehor teaches that [[everyone will be saved|Alma 1:4]] and that priests should be paid. When old Gideon argues with him, [[Nehor cuts him down|Alma 1:9]]. Alma, in his first year as judge, [[sentences him to die|Alma 1:14]], but [[the practice spreads|Alma 1:16]].")
E("mission-starts", "J1", 509.7, "NL", "journey",
  "Mosiah's sons go to the Lamanites",
  "Ammon, Aaron, Omner and Himni turn down the throne and [[set out in the first year of the judges|Alma 17:6]]. Their father had been promised that [[they would be kept safe|Mosiah 28:7]].",
  None, ["reunion"])
E("lamoni", "J1-14", 511.5, "NL", "word",
  "Ammon serves King Lamoni",
  "Offered a place at court, Ammon asks to be [[a servant|Alma 17:25]]. Three days later he [[defends the king's flocks|Alma 17:37]] at the waters of Sebus. Lamoni [[believes him|Alma 18:40]] and falls as if dead. When he wakes, [[he, his queen and many servants|Alma 19:35]] are converted. A servant, Abish, had [[gathered the crowd to see it|Alma 19:17]].")
E("old-king", "J1-14", 513, "NL", "word",
  "Aaron teaches Lamoni's father",
  "On the road Ammon [[overpowers Lamoni's father|Alma 20:20]], king of all the land, and wins Aaron's release from prison. Aaron then teaches the old king, who [[offers to give up all his sins|Alma 22:18]] to know God. He [[orders that the missionaries be left alone|Alma 23:1]], and [[thousands are converted|Alma 23:5]].")
E("amlici", "J5", None, "NL", "war",
  "Amlici tries to be king",
  "[[The vote goes against him|Alma 2:7]], so his followers [[crown him anyway|Alma 2:9]] and march. When they are beaten they join a Lamanite army. Alma, chief judge and commander, [[kills Amlici in single combat|Alma 2:31]] at the river Sidon.")
E("baptisms", "J7", None, "N", "word",
  "3,500 join the church",
  "War losses humble the people, and [[about 3,500 are baptized|Alma 4:5]] in one year. By [[the next year|Alma 4:6]] the church is growing proud of its fine clothes.")
E("alma-resigns", "J9", None, "N", "word",
  "Alma gives up the judgment seat",
  "Seeing inequality in the church, Alma [[hands the government to Nephihah|Alma 4:17]] so that he can [[preach full time|Alma 4:19]]. He starts [[in Zarahemla|Alma 5:1]] and goes on to [[Gideon|Alma 6:8]].")
E("ammonihah", "J10", None, "N", "word",
  "Alma and Amulek in Ammonihah",
  "The city [[spits on Alma and throws him out|Alma 8:13]]. An angel sends him back, and [[Amulek feeds him|Alma 8:21]] and joins him. They warn that [[Lamanites will destroy the city|Alma 9:18]]. The rulers [[burn the believers|Alma 14:8]] and jail the two men, until on [[the twelfth day of the tenth month|Alma 14:23]] [[the prison walls fall|Alma 14:27]]. Zeezrom, who had argued against them, is [[healed and baptized|Alma 15:11]].",
  None, ["ammonihah-falls"])
E("bury-weapons", "J11?", 519.05, "L", "word",
  "Converts bury their weapons",
  "Lamanite converts take the name [[Anti-Nephi-Lehies|Alma 23:17]] and [[bury their swords|Alma 24:17]] rather than ever kill again. When an army attacks they lie down and pray, and [[1,005 are killed|Alma 24:22]]. The attackers stop in shame, and [[more join than had died|Alma 24:26]].",
  ("Alma 24:18", "rather than shed the blood of their brethren they would give up their own lives"))
E("ammonihah-falls", "J11", 519.1, "NL", "war",
  "Ammonihah is destroyed in a day",
  "Angry at having killed their own, the Lamanites [[turn on the Nephites instead|Alma 25:2]]. On [[the fifth day of the second month|Alma 16:1]] they strike Ammonihah, and [[every person there dies|Alma 16:9]]. The ruin is called [[the Desolation of Nehors|Alma 16:11]].")
E("amulon-seed", "J11?", 519.6, "L", "war",
  "Abinadi's words come true",
  "In the fighting that follows, [[almost all the descendants of Noah's priests|Alma 25:4]] are killed. The rest seize power and [[burn Lamanites who believe|Alma 25:5]], then are [[hunted down|Alma 25:8]]. The record says this is [[what Abinadi foretold|Alma 25:9]].")
E("reunion", "J14?", None, "NL", "journey",
  "Alma meets the sons of Mosiah",
  "Traveling south, Alma is astonished to [[meet his old friends|Alma 17:1]] on their way home after [[fourteen years|Alma 17:4]]. Ammon is [[so happy that he falls to the ground|Alma 27:17]].")
E("jershon", "J15", 523.1, "LN", "journey",
  "Refuge in Jershon",
  "The converts are being killed again, so Ammon brings them north. The Nephites vote to [[give them the land of Jershon|Alma 27:22]] and guard it. They become [[the people of Ammon|Alma 27:26]].")
E("great-battle", "J15", 523.5, "NL", "war",
  "The worst battle since Lehi left",
  "Lamanite armies follow the refugees. It is [[a battle such as had never been known|Alma 28:2]] since Lehi left Jerusalem, with tens of thousands of Lamanites dead and [[mourning in every part of the land|Alma 28:4]].")
E("korihor", "J17", None, "N", "word",
  "Korihor argues against Christ",
  "[[No law punishes belief|Alma 30:7]], so Korihor preaches freely that [[no one can know the future|Alma 30:13]]. Jershon and Gideon send him on. Before Alma he demands a sign and is [[struck dumb|Alma 30:50]]. He dies begging, [[trampled among the Zoramites|Alma 30:59]].")
E("zoramites", "J17", 525.7, "N", "word",
  "The Zoramites on their tower",
  "Alma finds the Zoramites praying one at a time on [[a high stand called the Rameumptom|Alma 31:21]], thanking God that they are [[better than others|Alma 31:17]]. The poor, [[shut out of the synagogues they built|Alma 32:5]], listen to him compare the word to [[a seed|Alma 32:28]]. They are [[driven out|Alma 35:6]] and taken in at Jershon, and the Zoramites [[turn to the Lamanites|Alma 35:10]].")
E("zerahemnah", "J18", None, "NL", "war",
  "Captain Moroni's first command",
  "At [[twenty-five|Alma 43:17]], Moroni leads men in [[armor the Lamanites lack|Alma 43:21]]. Alma asks the Lord [[where the enemy is going|Alma 43:24]], and Moroni traps them at the Sidon. He stops the killing and offers [[peace for an oath|Alma 44:6]]. Zerahemnah agrees only after [[losing his scalp|Alma 44:12]] and most of his men.")
E("alma-leaves", "J19", None, "N", "word",
  "Alma prophesies and disappears",
  "Alma, having given [[the records to his son Helaman|Alma 37:1]], tells him privately that the Nephites will [[fall into unbelief 400 years after Christ appears to them|Alma 45:10]]. He leaves as if for Melek and is [[never heard of again|Alma 45:18]].",
  None, ["cumorah"])
E("title", "J19", 527.5, "N", "rule",
  "The title of liberty",
  "Amalickiah [[wants to be king|Alma 46:4]] and draws many after him. Moroni [[tears his coat and writes on it|Alma 46:12]], and people run to join him, [[tearing their own clothes as a pledge|Alma 46:21]]. Amalickiah [[escapes with a few men|Alma 46:33]].",
  ("Alma 46:12", "In memory of our God, our religion, and freedom, and our peace, our wives, and our children"))
E("amalickiah", "J19", 527.7, "L", "rule",
  "Amalickiah takes the Lamanite throne",
  "He tricks and [[slowly poisons Lehonti|Alma 47:18]], leader of the soldiers who refuse to fight. Then he has [[the king stabbed|Alma 47:24]], blames the king's servants, and [[marries the queen|Alma 47:35]].")
E("forts", "J19", 527.85, "NL", "war",
  "Attack on rebuilt Ammonihah",
  "On [[the tenth day of the eleventh month|Alma 49:1]] the Lamanites arrive expecting an easy win and find [[a wall of earth|Alma 49:4]]. They go on to the city of Noah and lose [[more than a thousand men|Alma 49:23]]. No Nephite dies.")
E("building", "J20-24", 528.5, "N", "rule",
  "New cities and a happy time",
  "Moroni rings the cities with [[earth, timber and towers|Alma 50:1]] and founds new ones by the east sea. The record says there was [[never a happier time|Alma 50:23]] since Nephi. In year 24 a land dispute sends [[Morianton's people north|Alma 50:29]], and Teancum [[turns them back|Alma 50:35]]. The chief judge dies, and [[his son Pahoran|Alma 50:40]] takes over.")
E("king-men", "J25", None, "NL", "war",
  "King-men, and Teancum's javelin",
  "Nobles called [[king-men|Alma 51:5]] lose a vote and refuse to defend the country. Moroni [[puts them down|Alma 51:17]], and 4,000 die. Meanwhile Amalickiah [[takes the city of Moroni|Alma 51:23]] and many more along the east coast. On the last night of the year Teancum creeps into his tent and [[kills him|Alma 51:34]].")
E("helaman-marches", "J26", None, "NL", "war",
  "Two thousand sons",
  "The people of Ammon [[nearly break their oath|Alma 53:14]] to help fight. Their sons, who never swore it, [[volunteer instead|Alma 53:16]] and choose Helaman to lead them. He marches with [[2,000 of them to the southwest|Alma 56:9]]. The new Lamanite king is [[Ammoron, Amalickiah's brother|Alma 52:3]].",
  ("Alma 56:47", "they had been taught by their mothers, that if they did not doubt, God would deliver them"))
E("mulek-city", "J28", 536.2, "NL", "war",
  "Moroni takes Mulek by a decoy",
  "Teancum [[lures the garrison out|Alma 52:22]] while Moroni [[takes the city|Alma 52:26]] behind them. The Lamanites, caught between three armies, [[begin to surrender|Alma 52:38]].")
E("antipas-march", "J28", 536.4, "NL", "war",
  "The young men's first battle",
  "Helaman draws the strongest Lamanite army out of Antiparah and [[runs from it for days|Alma 56:36]]. When it turns back, he asks his men whether they will fight. They do, and afterward he counts them: [[not one has been killed|Alma 56:56]].")
E("cumeni", "J29", None, "NL", "war",
  "Cumeni, Manti and Gid",
  "At Cumeni [[2,060 young men hold the line|Alma 57:20]]. [[Two hundred faint from loss of blood|Alma 57:25]], and all live. Helaman then takes Manti [[without bloodshed|Alma 58:28]]. In the east, Moroni [[frees the prisoners at Gid|Alma 55:20]] after getting their guards drunk.")
E("pahoran", "J30", None, "N", "rule",
  "Moroni's angry letter",
  "Short of men and food, Moroni [[accuses the government of neglect|Alma 60:7]]. Pahoran answers without anger that [[rebels have driven him out|Alma 61:5]] and have a king in Zarahemla. Moroni marches to him, and together they [[retake the capital|Alma 62:8]].",
  ("Alma 61:9", "you have censured me, but it mattereth not; I am not angry"))
E("war-ends", "J31", None, "NL", "war",
  "The long war ends",
  "Moroni's men [[climb into Nephihah by night|Alma 62:22]] and drive the Lamanites to one last camp. Teancum goes over the wall and [[kills King Ammoron|Alma 62:36]], but is caught and killed. The next day the Lamanites are [[driven out of the land|Alma 62:38]]. So long a war has [[hardened some people and softened others|Alma 62:41]].")
E("deaths", "J35-36", 543.6, "N", "records",
  "Helaman and Moroni die",
  "[[Helaman dies in year 35|Alma 62:52]] and [[Moroni in year 36|Alma 63:3]]. Helaman's brother [[Shiblon keeps the records|Alma 63:1]] and in year 39 [[passes them to Helaman's son|Alma 63:11]], also named Helaman.")
E("hagoth", "J37-38", 545.5, "N", "journey",
  "Hagoth's ships",
  "[[5,400 men with their families|Alma 63:4]] go north by land. Hagoth builds [[a very large ship|Alma 63:5]] and then others. The first comes back and [[sails again|Alma 63:7]], and is [[never heard of again|Alma 63:8]].")
E("kishkumen", "J40", None, "N", "secret",
  "Kishkumen murders the chief judge",
  "Three sons of Pahoran [[compete to succeed him|Helaman 1:3]]. The voters choose one, also named Pahoran. The supporters of the brother [[condemned for rebellion|Helaman 1:8]] send [[Kishkumen, who kills the new judge|Helaman 1:9]], then all [[swear to keep it secret|Helaman 1:11]].")
E("coriantumr2", "J41", None, "NL", "war",
  "Zarahemla is captured",
  "Coriantumr, [[a Nephite dissenter|Helaman 1:15]] with a Lamanite army, [[storms the capital|Helaman 1:20]] while its guard is down. He then marches into the middle of the country, where Moronihah, Captain Moroni's son, [[surrounds him|Helaman 1:31]] and [[takes the city back|Helaman 1:33]].")
E("gadianton", "J42", None, "N", "secret",
  "Gadianton's band forms",
  "[[Gadianton, a skilled talker|Helaman 2:4]], promises Kishkumen's group power if they make him judge. Helaman's servant [[kills Kishkumen|Helaman 2:9]] on his way to another murder, and the band [[flees into the wilderness|Helaman 2:11]]. Mormon adds that Gadianton will prove [[almost the entire destruction|Helaman 2:13]] of the Nephites.",
  later=["robbers-return"])
E("northward", "J46-49", 555.5, "NL", "journey",
  "Cement cities in the north",
  "After quarrels at home, [[many move far north|Helaman 3:3]], including [[some of the people of Ammon|Helaman 3:12]]. Trees are scarce, so they build [[with cement|Helaman 3:7]] and ship timber in. By year 49 there is peace, and [[tens of thousands are baptized|Helaman 3:26]].")
E("nephi-judge", "J53", None, "N", "rule",
  "Nephi becomes chief judge",
  "Helaman dies, and his elder son [[Nephi takes the judgment seat|Helaman 3:37]]. Helaman had named his sons [[Nephi and Lehi|Helaman 5:6]] so that they would remember the first ones.")
E("half-lost", "J57-61", 566.5, "NL", "war",
  "Half the land is lost",
  "Dissenters stir up the Lamanites, who [[take Zarahemla|Helaman 4:5]] and push the Nephites [[back to Bountiful|Helaman 4:6]]. By year 61 Moronihah has regained [[only half|Helaman 4:10]]. The book blames [[pride and neglect of the poor|Helaman 4:12]].")
E("prison-fire", "J62", None, "NL", "word",
  "Fire in a Lamanite prison",
  "Nephi [[gives up the judgment seat|Helaman 5:1]] to preach with Lehi. They are jailed in the land of Nephi and [[circled by fire|Helaman 5:23]] that does not burn them. In the dark a [[quiet voice|Helaman 5:30]] speaks three times. About [[300 people see it|Helaman 5:49]], and most of the Lamanites are converted. They [[give back the captured land|Helaman 5:52]].",
  ("Helaman 5:30", "it was a still voice of perfect mildness, as if it had been a whisper"))
E("open-borders", "J62-65", 572.5, "NL", "journey",
  "Everyone travels freely",
  "Now [[the Lamanites are the more righteous people|Helaman 6:1]], and they [[send preachers to the Nephites|Helaman 6:4]]. For the first time, people [[go wherever they like|Helaman 6:8]] in both lands and grow rich by trade.")
E("robbers-rule", "J66-68", 575.5, "NL", "secret",
  "The robbers take over the government",
  "Chief judge [[Cezoram is murdered|Helaman 6:15]], then his son. The Lamanites [[hunt the robbers down|Helaman 6:37]] by preaching to them. The Nephites join them, until the band [[controls the whole government|Helaman 6:39]].")
E("garden-tower", "J69-71", 578, "N", "word",
  "Nephi on his garden tower",
  "Praying aloud [[on a tower by the market road|Helaman 7:10]], Nephi draws a crowd. He says the chief judge is lying dead, [[killed by his own brother|Helaman 8:27]]. Runners find it so. Nephi is accused, and proves his case by telling them [[what the killer will say|Helaman 9:26]]. The Lord then gives him [[power to seal and loose|Helaman 10:7]].")
E("famine", "J73-76", 583, "NL", "word",
  "Nephi asks for famine instead of war",
  "Civil war is spreading, and Nephi prays for [[a famine|Helaman 11:4]] to stop the killing. By [[year 75|Helaman 11:6]] people are dying by the thousand. They [[get rid of the robbers|Helaman 11:10]], Nephi prays again, and [[rain comes in year 76|Helaman 11:17]].")
E("robbers-again", "J80-81", 589, "NL", "secret",
  "Robbers in the mountains",
  "Dissenters [[dig up Gadianton's old plans|Helaman 11:26]] and raid from the mountains. Two years of campaigns [[fail to clear them out|Helaman 11:32]].")
E("samuel", "J86", None, "LN", "word",
  "Samuel the Lamanite on the wall",
  "Shut out of Zarahemla, Samuel [[climbs the city wall|Helaman 13:4]] to speak. In [[five years|Helaman 14:2]], he says, there will be [[a night with no darkness|Helaman 14:4]] when Christ is born, and [[three days of darkness|Helaman 14:27]] when he dies. Within [[400 years|Helaman 13:9]] the Nephites will be destroyed. [[Stones and arrows miss him|Helaman 16:2]]. He goes home and is [[not heard of again|Helaman 16:8]].",
  ("Helaman 14:4", "there shall be one day and a night and a day, as if it were one day and there were no night"),
  ["birth-sign", "storm", "cumorah"])
E("deadline", "J91", None, "N", "records",
  "Nephi leaves, and the years match up",
  "Year 91 of the judges is also [[600 years since Lehi left|3 Nephi 1:1]]. Nephi gives the records to [[his son, also Nephi|3 Nephi 1:2]], walks out of the land, and [[no one knows where he went|3 Nephi 1:3]].")

# ------------------------------------------------------- From the sign onward
E("birth-sign", "J92", 600.02, "NL", "christ",
  "The night without darkness",
  "Unbelievers set [[a day to kill everyone who believes in the sign|3 Nephi 1:9]]. Nephi prays all day and is told, [[on this night the sign will be given|3 Nephi 1:13]]. The sun sets and [[it stays as light as midday|3 Nephi 1:15]]. [[A new star appears|3 Nephi 1:21]].",
  ("3 Nephi 1:13", "on the morrow come I into the world"))
E("new-calendar", "S9", None, "N", "records",
  "Three calendars meet",
  "The record pauses to count: [[100 years since King Mosiah|3 Nephi 2:5]], [[609 since Lehi left|3 Nephi 2:6]], and [[nine since the sign|3 Nephi 2:7]]. From here the Nephites [[count from the sign|3 Nephi 2:8]].")
E("united", "S13", None, "NL", "war",
  "Nephites and Lamanites join forces",
  "The robbers now threaten to destroy everyone. Converted Lamanites [[take up arms with the Nephites|3 Nephi 2:12]] and are [[counted among them|3 Nephi 2:14]].")
E("giddianhi", "S16-17", 616, "NL", "secret",
  "Surrender, says the robber chief",
  "Giddianhi writes to the governor, Lachoneus, demanding [[all their cities and land|3 Nephi 3:6]]. Lachoneus answers by [[gathering the whole people|3 Nephi 3:13]] into one place with [[seven years of food|3 Nephi 4:4]], leaving nothing to steal.")
E("robber-siege", "S19-21", 619.5, "NL", "war",
  "The robbers are starved out",
  "Hungry, Giddianhi attacks in [[the sixth month|3 Nephi 4:7]] and is [[killed as he runs|3 Nephi 4:14]]. Two years later his successor Zemnarihah [[lays siege|3 Nephi 4:16]] but has only game to eat. His army is cut off, thousands surrender, and he is [[hanged from a tree|3 Nephi 4:28]].")
E("collapse", "S29-30", 629.3, "NL", "rule",
  "The government falls apart",
  "Everyone goes home, builds roads, and does well for three years. Then people are [[ranked by wealth and schooling|3 Nephi 6:12]], and [[the church breaks up|3 Nephi 6:14]]. Judges [[secretly put prophets to death|3 Nephi 6:23]], and when challenged they conspire. [[The chief judge is murdered|3 Nephi 7:1]], and the country [[splits into tribes|3 Nephi 7:2]].")
E("nephi-ministers", "S31-33", 631.5, "NL", "word",
  "Nephi preaches among the tribes",
  "Nephi [[raises his brother from the dead|3 Nephi 7:19]] and heals many. In year 31 [[few believe|3 Nephi 7:21]]. By year 33 [[many are baptized|3 Nephi 7:26]], and people begin to [[watch for Samuel's second sign|3 Nephi 8:3]].")
E("storm", "S34", 633.01, "NL", "christ",
  "Storm, and three days of darkness",
  "It comes on [[the fourth day of the first month|3 Nephi 8:5]], if [[the record keeper made no mistake|3 Nephi 8:2]]. [[Zarahemla burns|3 Nephi 8:8]], [[Moroni sinks into the sea|3 Nephi 8:9]], and [[earth covers Moronihah|3 Nephi 8:10]], all in about [[three hours|3 Nephi 8:19]]. Then no fire will light for [[three days|3 Nephi 8:23]]. A voice names the cities, and says he is [[Jesus Christ|3 Nephi 9:15]].",
  ("3 Nephi 8:25", "O that we had repented before this great and terrible day"))
E("appears", "S34", 633.5, "NL", "christ",
  "Christ visits the people at Bountiful",
  "At [[the temple in Bountiful|3 Nephi 11:1]] a crowd hears a voice three times, then sees [[a man in white come down|3 Nephi 11:8]]. [[One by one they touch the marks|3 Nephi 11:15]] in his hands and side. He gives power to baptize, chooses [[twelve|3 Nephi 12:1]], teaches, [[heals the sick|3 Nephi 17:9]], and [[blesses the children|3 Nephi 17:21]]. The book places this [[in the ending of the 34th year|3 Nephi 10:18]].",
  ("3 Nephi 11:10", "Behold, I am Jesus Christ, whom the prophets testified shall come into the world"))
E("next-day", "S34", 633.52, "NL", "christ",
  "A second day, and a missing verse",
  "Word spreads [[all night|3 Nephi 19:3]], and a much larger crowd comes. Reviewing the records, Jesus asks why they left out [[Samuel's prophecy that the dead would rise|3 Nephi 23:9]], and has it [[written in|3 Nephi 23:13]]. He teaches for [[three days|3 Nephi 26:13]] and appears often after that.")
E("three", "S34-35", 634, "NL", "christ",
  "Three disciples stay",
  "Jesus says the church should [[carry his name|3 Nephi 27:8]]. Nine disciples ask to come to him when their lives are over. Three want what John wanted, and are told they will [[never taste death|3 Nephi 28:7]].",
  later=["mormon-visited"])
E("all-converted", "S36", None, "NL", "word",
  "One people",
  "By year 36 [[everyone in the land is converted|4 Nephi 1:2]], and they hold [[all things in common|4 Nephi 1:3]]. They [[rebuild Zarahemla|4 Nephi 1:8]]. The next 160 years take the book barely a page.",
  ("4 Nephi 1:17", "neither were there Lamanites, nor any manner of -ites; but they were in one"))
E("amos", "S110", None, "NL", "records",
  "The first generation is gone",
  "By year 100 the disciples have died, [[all but the three|4 Nephi 1:14]]. Soon after year 110 a later Nephi, who kept the record, dies and [[Amos keeps the record|4 Nephi 1:19]] for [[84 years|4 Nephi 1:20]]. In his time a small group [[leaves the church and takes the name Lamanites|4 Nephi 1:20]].")
E("pride", "S201", None, "NL", "rule",
  "Fine clothes and classes",
  "Some begin to wear [[costly clothes and pearls|4 Nephi 1:24]]. Goods are [[no longer shared|4 Nephi 1:25]], people [[divide into classes|4 Nephi 1:26]], and by year 210 there are [[many churches|4 Nephi 1:27]]. The three disciples are [[thrown into furnaces|4 Nephi 1:32]] and walk out.")
E("division", "S231", None, "NL", "rule",
  "Nephites and Lamanites again",
  "[[A great division|4 Nephi 1:35]] brings back the old names. Those who believe are [[called Nephites|4 Nephi 1:36]], and those who reject the gospel are [[called Lamanites|4 Nephi 1:38]]. The old family line no longer decides it.")
E("robbers-return", "S244", None, "NL", "secret",
  "Gadianton's oaths return",
  "By year 244 the wicked are [[the larger part|4 Nephi 1:40]], and they [[bring back the secret oaths|4 Nephi 1:42]]. By year 300 [[both peoples are alike in wickedness|4 Nephi 1:45]], and robbers are [[everywhere|4 Nephi 1:46]].")
E("ammaron", "S320", None, "N", "records",
  "Ammaron hides the records",
  "Ammaron [[hides all the sacred records|4 Nephi 1:48]]. He tells [[a serious ten-year-old named Mormon|Mormon 1:2]] to watch what happens, and at [[about 24|Mormon 1:3]] to fetch the plates of Nephi from the hill Shim.",
  later=["fetches"])
E("mormon-visited", "S325?", 924.5, "N", "christ",
  "Mormon is visited by the Lord",
  "Carried south at [[eleven|Mormon 1:6]], Mormon sees a land [[covered with buildings|Mormon 1:7]], and a new war. The three disciples are [[taken away|Mormon 1:13]]. At fifteen he is [[visited by the Lord|Mormon 1:15]], but he is [[forbidden to preach|Mormon 1:16]]. His son Moroni writes later that [[the two of them had seen the three|Mormon 8:11]].")
E("mormon-leads", "S326", None, "NL", "war",
  "A general in his sixteenth year",
  "[[In his sixteenth year|Mormon 2:2]] Mormon is given command of the Nephite armies. They retreat to the west coast. In year 330 he [[beats 44,000 Lamanites with 42,000|Mormon 2:9]]. The people mourn, but it is [[not repentance|Mormon 2:13]].")
E("fetches", "S345", None, "N", "records",
  "Mormon has the plates of Nephi",
  "Driven north to Jashon, near [[where Ammaron hid the records|Mormon 2:17]], Mormon has by now taken up the plates and written [[a full account|Mormon 2:18]] there, and a shorter one on his own plates. In year 346, with [[30,000 against 50,000|Mormon 2:25]], the Nephites hold.")
E("treaty", "S350", None, "NL", "rule",
  "A treaty divides the land",
  "The Nephites get [[the north, as far as the narrow passage|Mormon 2:29]], and the Lamanites the south. There are [[ten years without battle|Mormon 3:1]], and Mormon spends them preparing for the next war. Told to call for repentance, he does, [[in vain|Mormon 3:3]].")
E("refuses", "S361-362", 961.5, "NL", "war",
  "Mormon refuses to lead",
  "Two victories at Desolation make the Nephites boast and [[swear revenge|Mormon 3:10]]. Mormon [[resigns his command|Mormon 3:11]] and stands by as a witness.",
  ("Mormon 3:12", "my soul had been poured out in prayer unto my God all the day long for them"))
E("desolation", "S363-367", 964, "NL", "war",
  "Desolation changes hands",
  "The Nephites attack first and [[lose Desolation|Mormon 4:2]]. For four years it is won and lost. The Lamanites [[sacrifice women and children to idols|Mormon 4:14]], and the Nephites, enraged, [[drive them out|Mormon 4:15]]. Then there is quiet for eight years.")
E("retreat", "S375", None, "NL", "war",
  "The long retreat begins",
  "From year 375 the Nephites [[never win ground again|Mormon 4:18]]. Mormon moves [[every record out of the hill Shim|Mormon 4:23]] and, without hope, [[takes command again|Mormon 5:1]]. In 380 they flee, and [[the slower ones are cut down|Mormon 5:7]].")
E("cumorah", "S385", None, "NL", "war",
  "The end of the Nephites at Cumorah",
  "Mormon writes to the Lamanite king [[asking for time to gather|Mormon 6:2]]. When [[384 years have passed|Mormon 6:5]], everyone is at Cumorah. He [[hides the records in the hill|Mormon 6:6]] and keeps back a few plates for his son Moroni. Twenty-three groups of ten thousand fall. [[Twenty-four people|Mormon 6:11]] are left to look over the field the next morning.",
  ("Mormon 6:17", "O ye fair ones, how could ye have departed from the ways of the Lord!"))
E("moroni-alone", "S400", None, "NL", "records",
  "Moroni is alone",
  "The survivors have been [[hunted down|Mormon 8:2]], his father among them. Moroni [[finishes his father's record|Mormon 8:1]], with [[no ore to make more plates|Mormon 8:5]]. The Lamanites are [[at war with each other|Mormon 8:8]]. He goes on to shorten [[the 24 Jaredite plates|Ether 1:2]] into the book of Ether.",
  ("Mormon 8:3", "I even remain alone to write the sad tale of the destruction of my people"))
E("farewell", "S421", None, "NL", "records",
  "Moroni seals the record",
  "Still in hiding, because he [[will not deny Christ|Moroni 1:3]], Moroni writes a little more than he had planned. [[More than 420 years after the sign|Moroni 10:1]] he addresses the Lamanites, asks readers to [[ask God whether it is true|Moroni 10:4]], and [[says goodbye|Moroni 10:34]].",
  ("Moroni 10:34", "I bid unto all, farewell"))

# Who held the plates: (from, to, name, reference, note). Years since Lehi left.
KEEPERS = [
    (0, 55, "Nephi", "1 Nephi 19:1", ""),
    (55, 120, "Jacob", "Jacob 1:2", "small plates"),
    (120, 179, "Enos", "Jacob 7:27", "small plates"),
    (179, 238, "Jarom", "Jarom 1:1", "small plates"),
    (238, 282, "Omni", "Jarom 1:15", "small plates"),
    (282, 320, "Amaron", "Omni 1:3", "small plates"),
    (320, 345, "Chemish", "Omni 1:8", "small plates"),
    (345, 375, "Abinadom", "Omni 1:10", "small plates"),
    (375, 445, "Amaleki", "Omni 1:12", "small plates"),
    (445, 476, "Benjamin", "Omni 1:25", ""),
    (476, 508, "Mosiah", "Mosiah 1:16", ""),
    (508, 527, "Alma the Younger", "Mosiah 28:20", ""),
    (527, 544, "Helaman", "Alma 37:1", ""),
    (544, 547, "Shiblon", "Alma 63:1", ""),
    (547, 561, "Helaman, son of Helaman", "Alma 63:11", ""),
    (561, 599.9, "Nephi, son of Helaman", "Helaman 3:37", ""),
    (599.9, 670, "Nephi, son of Nephi", "3 Nephi 1:2", ""),
    (670, 710, "a later Nephi", "4 Nephi 1:19", ""),
    (710, 794, "Amos", "4 Nephi 1:19", ""),
    (794, 905, "Amos, son of Amos", "4 Nephi 1:21", ""),
    (905, 935, "Ammaron", "4 Nephi 1:47", ""),
    (935, 985, "Mormon", "Mormon 2:17", ""),
    (985, 1021, "Moroni", "Mormon 8:1", ""),
]
