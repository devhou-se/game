const Interactions = {
    RULES: [
        { kind: 'vending', group: 'shop', pattern: /vending-machine/, footprint: true },
        { kind: 'counter', group: 'shop', pattern: /^(blue-shrine-platform-base|office-counter|konbini-counter)/, footprint: true, room: 'konbini' },
        // the 7-Eleven kiosk inside a station (tools/generate_stations.py): the whole
        // booth is the till, in any room - a station is not an `interior`
        { kind: 'counter', group: 'shop', pattern: /^station-kiosk/, footprint: true },
        // an airport (tools/generate_airports.py, issue #218): the pub's bar is a till like the
        // kiosk, and the gate or the board beside it opens the flights (GameScene, StationPicker)
        { kind: 'pub', group: 'shop', pattern: /^airport-bar/, footprint: true },
        { kind: 'flights', group: 'flights', pattern: /^airport-(gate|board)/, footprint: true },
        // Odori Park's hot-drinks tent (issue #219): a stall that sells over its counter, as a machine does
        { kind: 'stall', group: 'shop', pattern: /^snowfest-stall-drinks/, footprint: true },
        // an underground arcade (tools/generate_chikagai.py): three of its shopfronts sell over the counter
        { kind: 'bakery', group: 'shop', pattern: /^chika-shop-bakery/, footprint: true },
        { kind: 'kissa', group: 'shop', pattern: /^chika-shop-kissa/, footprint: true },
        { kind: 'standbar', group: 'shop', pattern: /^chika-shop-bar/, footprint: true },
        // the pub in Sendai (tools/generate_pub.py, issue #217): the bar is the till
        { kind: 'taproom', group: 'shop', pattern: /^pub-in-bar/, footprint: true },
        // Arbory Afloat on San Franbourne's river: the bar under the awning is the till
        { kind: 'afloat', group: 'shop', pattern: /^sfb-afloat-bar/, footprint: true },
        // the distillery's tasting bar in Sendai (tools/generate_distillery.py, issue #217): the counter is the till
        { kind: 'tasting', group: 'shop', pattern: /^distillery-in-counter/, footprint: true },
        // Susukino's ramen alley (issue #219, stage 4): a counter under a noren, eaten at as a yatai is
        { kind: 'ramen', group: 'shop', pattern: /^susukino-ramen-stall/, footprint: true },
        // Fukuoka's ramen yatai (issue #367): the same, with its own bowl (the yakitori and oden carts sell nothing)
        { kind: 'yatai', group: 'shop', pattern: /^yatai-ramen/, footprint: true },
        // MOS Burger in Osaka (issue #377): its counter, and every table - pressed towards from a chair
        { kind: 'mos', group: 'shop', pattern: /^mos-in-(counter|table)/, footprint: true },
        { kind: 'drinks', group: 'shop', pattern: /^(office-(shelf-drinks|shelf-glass|fridge|freezer)|konbini-coffee)/, footprint: true, room: 'konbini' },
        { kind: 'snacks', group: 'shop', pattern: /^(office-shelf-snacks|konbini-(chiller|gondola-(snacks|noodles|bread)))/, footprint: true, room: 'konbini' },
        { kind: 'venue', group: 'shop', pattern: /^(office-counter2|izakaya-in-bar|karaoke-in-bar|crabshop-counter|don-takote-till|shateki-in-counter)/, footprint: true, room: 'venue' },
        { kind: 'venue', group: 'shop', pattern: /^(omiyage|drugstore|bookshop|ramenya)-in-counter/, footprint: true, room: 'venue' },   // and the ramen bars' counter, bumped from its stools (#443)
        // CoCo Ichibanya's counter in Osaka (tools/generate_coco.py, issue #376): bumped from its stools
        { kind: 'venue', group: 'shop', pattern: /^coco-in-counter/, footprint: true, room: 'venue' },
        // the Higashi Chaya teahouses of Kanazawa (issue #475, tools/generate_houses.py CHAYA): the low table
        // is the till; the hearth, the gold screen and the shamisen say a line
        { kind: 'venue', group: 'shop', pattern: /^chaya-in-table/, footprint: true, room: 'venue' },
        { kind: 'tea-hearth', group: 'flavour', pattern: /^chaya-in-ro/, footprint: true, say: 'the iron kettle murmurs over the charcoal. the old name for that sound is wind in the pines' },
        { kind: 'gold-screen', group: 'flavour', pattern: /^chaya-in-byobu/, footprint: true, say: 'a folding screen in kanazawa gold leaf, beaten so thin a breath would carry it off' },
        { kind: 'shamisen', group: 'flavour', pattern: /^chaya-in-shamisen/, footprint: true, say: 'a shamisen on its stand, tuned and waiting. the geiko is out. you leave it be' },
        // Shinsekai's gyoza izakaya (tools/generate_houses.py IZAKAYA, issue #471): the whole counter, bumped from
        // its stools or from the floor at either end
        { kind: 'venue', group: 'shop', pattern: /^gyoza-in-counter/, footprint: true, room: 'venue' },
        // the okonomiyaki house's counter in Osaka (tools/generate_houses.py OKONOMIYAKI, issue #472): every length
        // is the till, bumped from its stools or from the floor at either end
        { kind: 'venue', group: 'shop', pattern: /^okonomiyaki-in-counter/, footprint: true, room: 'venue' },
        // the keeper's desk of Shinsekai's shogi parlour (tools/generate_houses.py SHOGI, issue #473) is its till
        { kind: 'venue', group: 'shop', pattern: /^shogi-in-desk/, footprint: true, room: 'venue' },
        // Kanazawa's whisky bar (tools/generate_houses.py WHISKY, issue #477): the counter is the till, bumped from a stool
        { kind: 'venue', group: 'shop', pattern: /^whisky-in-counter/, footprint: true, room: 'venue' },
        // Kyu-Karuizawa Ginza's three (issue #562; tools/generate_houses.py BOULANGERIE, JAMSHOP, LOUNGE): each counter is the till
        { kind: 'venue', group: 'shop', pattern: /^karuizawa-(bakery|jam|lounge)-in-counter/, footprint: true, room: 'venue' },
        // the Nakamise stall halls of Asakusa (issue #479; tools/generate_houses.py NAKAMISE): the counter is the till
        { kind: 'venue', group: 'shop', pattern: /^nakamise-in-counter/, footprint: true, room: 'venue' },
        { kind: 'water', group: 'water', pattern: /^(office-watercooler|konbini-water)/, footprint: true, room: 'konbini' },
        // people who are part of a picture, not staff NPCs (issue #540): they answer a bump in their own words
        { kind: 'miko', group: 'flavour', pattern: /^shrine-in-counter/, footprint: true, say: '"Charms for the road, for exams, for luck in love. A fortune is a hundred yen."' },
        { kind: 'zoo-ticket-clerk', group: 'flavour', pattern: /^zoo-ticket-booth/, footprint: true, say: '"Closed for today, sorry. The penguins walk at eleven tomorrow."' },
        // inside a shrine's worship hall (tools/generate_shrines.py; src/ShrineVisit.js)
        { kind: 'offering', group: 'shrine', pattern: /^shrine-in-saisen/, footprint: true },
        { kind: 'omikuji', group: 'shrine', pattern: /^shrine-in-omikuji_/, footprint: true },
        // inside the palace's audience hall (tools/generate_palace.py; src/PalaceVisit.js)
        { kind: 'audience', group: 'palace', pattern: /^palace-in-dais/, footprint: true },
        { kind: 'guestbook', group: 'palace', pattern: /^palace-in-guestbook/, footprint: true },
        // inside a temple's main hall (tools/generate_temple.py; src/TempleVisit.js), and the Great Buddha Hall in
        // Nara (tools/generate_houses.py DAIBUTSUDEN, issue #522), which has the burner and the box
        { kind: 'incense', group: 'temple', pattern: /^(temple|daibutsuden)-in-jokoro/, footprint: true },
        // (a pagoda's ground floor has the same box: tools/generate_pagodas.py, issue #214; and Zuihoden's worship
        // room in Sendai, tools/generate_houses.py ZUIHODEN, issue #515)
        { kind: 'offering', group: 'temple', pattern: /^(temple|pagoda|zuihoden|daibutsuden)-in-saisen/, footprint: true },
        { kind: 'drawers', group: 'temple', pattern: /^temple-in-omikuji/, footprint: true },
        { kind: 'pond', group: 'pond', pattern: /^pond-autotile/ },
        { kind: 'clock', group: 'clock', pattern: /^(office-clock|office-poster-menu)/ },
        // a 7-Eleven's clock is part of its back wall (tools/generate_konbinis.py, issue #221): the
        // sprite sits on the wall's upper cell and the bump lands on the lower one (the Izakaya's too, issue #286)
        { kind: 'clock', group: 'clock', pattern: /^(konbini|izakaya-in)-wall-clock/, footprint: true },
        // a home's furniture (issue #208, tools/generate_houses.py): a bump says one line
        // (`say`, shown as a toast by GameScene) and nothing else happens
        { kind: 'kotatsu', group: 'flavour', pattern: /^home-kotatsu/, footprint: true, say: 'the kotatsu is warm. you could stay under it all winter' },
        { kind: 'hearth', group: 'flavour', pattern: /^home-irori/, footprint: true, say: 'the kettle over the hearth is just starting to sing' },
        { kind: 'stove', group: 'flavour', pattern: /^home-stove/, footprint: true, say: 'the stove ticks. the kettle on it is nearly boiling' },
        { kind: 'television', group: 'flavour', pattern: /^home-tv/, footprint: true, say: 'the weather: snow in the north, and more tomorrow' },
        { kind: 'bookshelf', group: 'flavour', pattern: /^home-bookshelf/, footprint: true, say: 'paperbacks, a road atlas, and manga read to pieces' },
        // the souvenir shelf at home (#564): what is on it is the progression's (Souvenirs.text says it)
        { kind: 'souvenirs', group: 'flavour', pattern: /^home-souvenir-shelf/, footprint: true, say: 'an empty shelf, for the things you bring home' },
        // Tanukikoji's souvenir shop and drugstore (issue #371)
        { kind: 'omiyage-sign', group: 'flavour', pattern: /^omiyage-in-sign/, footprint: true, say: 'hokkaido omiyage: one box for the office, one for the neighbours, one for the train' },
        { kind: 'omiyage-rack', group: 'flavour', pattern: /^omiyage-in-rack/, footprint: true, say: 'every box says hokkaido only. so does every box in every shop in hokkaido' },
        { kind: 'omiyage-boxes', group: 'flavour', pattern: /^omiyage-in-(crates|boxes)/, footprint: true, say: 'boxes packed for the flight home. somebody has drawn a bear on the top one' },
        { kind: 'tonics', group: 'flavour', pattern: /^drugstore-in-shelf-drinks/, footprint: true, say: 'small brown bottles, each promising to fix a different part of tomorrow morning' },
        { kind: 'first-aid', group: 'flavour', pattern: /^drugstore-in-shelf-aid/, footprint: true, say: 'plasters, eye drops, heat packs for your pockets. sapporo in february, sorted' },
        { kind: 'sale-basket', group: 'flavour', pattern: /^drugstore-in-basket/, footprint: true, say: 'the sale basket. everything in it is 10% off something' },
        // a tower's lobby (issue #216, the same generator): the directory board says a line...
        { kind: 'directory', group: 'flavour', pattern: /^lobby-directory/, footprint: true, say: 'three teams are hiring, the directory says. ask at the desk' },
        // ...and the reception desk and the lifts are the job (issue #226; src/Career.js): the desk
        // asks which of three jobs (#459), a lift asks which floor of its tower to take you to (#452),
        // and upstairs a desk's computer, sat at from its chair, is the shift (#454)
        { kind: 'desk', group: 'career', pattern: /^lobby-desk/, footprint: true },
        { kind: 'lift', group: 'career', pattern: /^lobby-lift/, footprint: true },
        { kind: 'computer', group: 'career', pattern: /^office-desk-computer/, footprint: true },
        // an office floor (issue #551): the cooler pours the konbini's cup of water; the rest say a line
        { kind: 'water', group: 'water', pattern: /^office-watercooler/, footprint: true, room: 'office' },
        { kind: 'kitchenette', group: 'flavour', pattern: /^home-kitchen/, footprint: true, room: 'office', say: 'one clean mug on the rack and a sink full of the other kind. the kettle is still warm' },
        { kind: 'beer-fridge', group: 'flavour', pattern: /^openplan-beer-fridge/, footprint: true, say: 'the beer fridge. a note on the door says not before five. nobody has signed it' },
        { kind: 'office-view', group: 'flavour', pattern: /^openplan-window/, footprint: true, say: 'the towers across the avenue, glass to the top. on one floor somebody is looking back at you' },
        { kind: 'ping-pong', group: 'flavour', pattern: /^openplan-pingpong/, footprint: true, say: 'the ping-pong table. bats down, ball gone. the stand-up must have started' },
        // the palace's audience hall (issue #215): the armour, the swords, the guard's post
        { kind: 'armour', group: 'flavour', pattern: /^palace-in-armour/, footprint: true, say: 'the armour has not been worn in two hundred years. it still looks ready before you do' },
        { kind: 'swords', group: 'flavour', pattern: /^palace-in-swords/, footprint: true, say: 'three swords on a rack, peace-knotted. the sign you cannot read says do not touch' },
        { kind: 'guard-post', group: 'flavour', pattern: /^palace-in-guardpost/, footprint: true, say: 'the guard has stepped out. his man-catcher has not' },
        // a temple's main hall (issue #213): the charm counter, the sanctum, the drum, the bowl bell, the candles, the tied fortunes
        { kind: 'charms', group: 'flavour', pattern: /^temple-in-wall-charms/, footprint: true, say: 'charms for safe travel, for exams, for a good match. nobody is at the counter to sell you one' },
        { kind: 'sanctum', group: 'flavour', pattern: /^temple-in-naijin/, footprint: true, say: 'the Kannon behind the curtain has been shown to nobody for thirteen hundred years. not to you either' },
        { kind: 'temple-drum', group: 'flavour', pattern: /^temple-in-drum/, footprint: true, say: 'the drum is taller than you are. the sticks are right there. you leave them right there' },
        { kind: 'bowl-bell', group: 'flavour', pattern: /^temple-in-keisu/, footprint: true, say: 'you flick the rim of the great bowl with a fingernail. it hums for a very long time' },
        { kind: 'votive-candles', group: 'flavour', pattern: /^temple-in-candles/, footprint: true, say: 'a rack of small candles, each one somebody\'s wish. the wax is still warm' },
        { kind: 'tied-fortunes', group: 'flavour', pattern: /^temple-in-musubi/, footprint: true, say: 'bad fortunes are tied here and left behind. there are a great many of them' },
        // the pub in Sendai (issue #217): the baseball on the big screen (post 505's own words), the darts, the specials
        { kind: 'baseball', group: 'flavour', pattern: /^pub-in-wall-tv/, footprint: true, say: 'the baseball is on. a man in a gold chain claps for the Eagles and the bar claps with him' },
        { kind: 'darts', group: 'flavour', pattern: /^pub-in-wall-darts/, footprint: true, say: 'three darts in the wall, none in the board. nobody is owning up' },
        { kind: 'specials', group: 'flavour', pattern: /^pub-in-chalkboard/, footprint: true, say: 'today\'s special is fish and chips. it has been today\'s special for some years' },
        // Susukino's karaoke bar (issue #372): the screen on its back wall, and the microphone stand
        { kind: 'karaoke-screen', group: 'flavour', pattern: /^karaoke-in-wall-screen/, footprint: true, say: 'next up: a ballad about a snowy night in susukino. the last singer scored 62' },
        { kind: 'karaoke-mic', group: 'flavour', pattern: /^karaoke-in-mic/, footprint: true, say: 'you tap the microphone. it is on. the whole bar now knows you are here' },
        // Shinsekai's retro arcade (issue #470): nothing is sold; the cabinets, the cranes, the tables and the prize counter say a line
        { kind: 'arcade-cabinet', group: 'flavour', pattern: /^arcade-in-cabinet/, footprint: true, say: 'insert coin, the screen says. every high score belongs to somebody called aaa' },
        { kind: 'crane-machine', group: 'flavour', pattern: /^arcade-in-crane/, footprint: true, say: 'the claw lifts the plush, carries it almost to the chute, and lets go. one more go' },
        { kind: 'table-cabinet', group: 'flavour', pattern: /^arcade-in-table/, footprint: true, say: 'a game under the glass of a table. the invaders come down one more row' },
        { kind: 'prize-counter', group: 'flavour', pattern: /^arcade-in-counter/, footprint: true, say: 'prizes under glass, priced in tickets. the big bear is 9,999. you have none' },
        // Zuihoden's worship room in Sendai (issue #515): nothing is sold; the statue, the relics and the armour say a line
        { kind: 'masamune-statue', group: 'flavour', pattern: /^zuihoden-in-shrine/, footprint: true, say: 'date masamune, seated in court dress. the one-eyed dragon, carved with two eyes: he asked for that' },
        { kind: 'zuihoden-relics', group: 'flavour', pattern: /^zuihoden-in-case/, footprint: true, say: 'from his grave: a sword, a writing box, a pipe, and one of the oldest pencils in japan' },
        { kind: 'zuihoden-armour', group: 'flavour', pattern: /^zuihoden-in-armour/, footprint: true, say: 'black lacquer, five plates, a gold crescent on the helmet. you would know him a battlefield away' },
        // Okayama Castle's keep (issue #521; tools/generate_houses.py KEEP, build_keep): nothing is sold
        { kind: 'keep-palanquin', group: 'flavour', pattern: /^okayama-keep-in-palanquin/, footprint: true, say: "a lord's palanquin, black lacquer and gold. four bearers, one passenger, no legroom" },
        { kind: 'keep-armour', group: 'flavour', pattern: /^okayama-keep-in-armour/, footprint: true, say: 'a suit of armour on its box, laced in dark blue. it has outlasted everyone who wore it' },
        { kind: 'keep-shachi', group: 'flavour', pattern: /^okayama-keep-in-shachi/, footprint: true, say: 'a gilded roof fish, tail in the air. gold on a black keep: they called it the golden crow' },
        { kind: 'keep-rack', group: 'flavour', pattern: /^okayama-keep-in-wall-rack/, footprint: true, say: 'spears and matchlocks, tagged and dusted. the order to take them down never came' },
        { kind: 'keep-view', group: 'flavour', pattern: /^okayama-keep-in-window/, footprint: true, say: 'korakuen across the river: the lawn, the pond, the little hill. laid out to be seen from here' },
        // Himeji Castle's keep (issue #520, tools/generate_houses.py HIMEJI_KEEP, build_keep): nothing is sold
        { kind: 'himeji-rack', group: 'flavour', pattern: /^himeji-keep-in-wall-rack/, footprint: true, say: 'spears and matchlocks on their pegs along the wall. built for a siege that never came' },
        { kind: 'himeji-armour', group: 'flavour', pattern: /^himeji-keep-in-armour/, footprint: true, say: 'armour laced in green, a gold butterfly on its box: the ikeda crest. terumasa raised this keep' },
        { kind: 'himeji-model', group: 'flavour', pattern: /^himeji-keep-in-model/, footprint: true, say: 'the keep in miniature, beam by beam. two great pillars run from the cellar to the top floor' },
        { kind: 'himeji-view', group: 'flavour', pattern: /^himeji-keep-in-window/, footprint: true, say: 'the white wall, the moat, the avenue, koko-en beyond. the way you came, all of it, from above' },
        // the gassho farmhouse museum of Shirakawa-go (issue #517, tools/generate_houses.py GASSHO): nothing is
        // sold; the hearth is a home's and says its line
        { kind: 'farm-tools', group: 'flavour', pattern: /^gassho-in-wall-tools/, footprint: true, say: 'a hoe, a sickle, a two-man saw and snowshoes, hung where the last hands left them' },
        { kind: 'straw-coat', group: 'flavour', pattern: /^gassho-in-wall-mino/, footprint: true, say: 'a straw raincoat and a sedge hat. the winter coat, for a valley that gets three metres of snow' },
        { kind: 'loft-ladder', group: 'flavour', pattern: /^gassho-in-ladder/, footprint: true, say: 'a ladder up to the loft where the silkworms were kept. roped off, and steeper than it looks' },
        { kind: 'silkworm-trays', group: 'flavour', pattern: /^gassho-in-trays/, footprint: true, say: 'trays for silkworms. the roof is this steep to make room for floors of them' },
        { kind: 'rice-bales', group: 'flavour', pattern: /^gassho-in-bales/, footprint: true, say: 'rice bales in woven straw. sixty kilos each, carried in on one shoulder' },
        // the Great Buddha Hall in Nara (tools/generate_houses.py DAIBUTSUDEN, issue #522)
        { kind: 'great-buddha', group: 'flavour', pattern: /^daibutsuden-in-buddha/, footprint: true, say: 'the great buddha, fifteen metres of bronze. one hand says fear not, the other gives. you feel small' },
        { kind: 'pillar-hole', group: 'flavour', pattern: /^daibutsuden-in-pillar-hole/, footprint: true, say: 'a hole through the pillar, the size of his nostril. squeeze through and the next life goes well' },
        { kind: 'hall-pillar', group: 'flavour', pattern: /^daibutsuden-in-pillar_/, footprint: true, say: 'a pillar of cypress staves bound in iron hoops. no single tree was big enough' },
        // the Izakaya in Tokyo (issue #286): the menu strips on its back wall
        { kind: 'menu-strips', group: 'flavour', pattern: /^izakaya-in-wall-menu/, footprint: true, say: 'beer, edamame, karaage, in a hand that has written them ten thousand times. order at the counter' },
        // the distillery in Sendai (issue #217): the one pot still, and the casks on the wall and on the floor
        { kind: 'pot-still', group: 'flavour', pattern: /^distillery-in-still/, footprint: true, say: 'a copper pot still, warm to the hand. whatever is in it will be ready in about twelve years' },
        { kind: 'casks', group: 'flavour', pattern: /^distillery-in-(wall-casks|cask)/, footprint: true, say: 'the casks are asleep. the chalk on the nearest one says not before 2037' },
        // Canal City's atrium in Fukuoka (issue #217): the fountain in the canal, and the five shopfronts. Nothing is sold
        { kind: 'mall-fountain', group: 'flavour', pattern: /^mall-in-fountain/, footprint: true, say: 'the jets rest between shows. the next water performance starts just after you leave' },
        { kind: 'mall-fashion', group: 'flavour', pattern: /^mall-in-front-fashion/, footprint: true, say: 'winter coats in the window, in sizes for somebody smaller' },
        { kind: 'mall-toys', group: 'flavour', pattern: /^mall-in-front-toys/, footprint: true, say: 'a wall of capsule toys and plushies. the big one is not for sale' },
        { kind: 'mall-okonomiyaki', group: 'flavour', pattern: /^mall-in-front-okonomiyaki/, footprint: true, say: 'okonomiyaki, made in front of you. the queue says it is good. opinions differ' },
        { kind: 'mall-cafe', group: 'flavour', pattern: /^mall-in-front-cafe/, footprint: true, say: 'the cafe has a queue for the queue' },
        { kind: 'mall-ramen', group: 'flavour', pattern: /^mall-in-front-ramen/, footprint: true, say: 'the ramen stadium is five floors up. the escalator is part of the wall' },
        // the crab shop of Tanukikoji in Sapporo (issue #370): the crab tanks and the ice display say a line
        { kind: 'crab-tank', group: 'flavour', pattern: /^crabshop-tank/, footprint: true, say: 'hairy crabs, stacked three deep. one of them has seen you' },
        { kind: 'ice-display', group: 'flavour', pattern: /^crabshop-ice/, footprint: true, say: 'crab, squid and silver fish on crushed ice. the prices are by the hundred grams' },
        // Heiwa-dori's bookshop in Asahikawa (issue #478): the wall of shelves, a stack, the reading table and the box
        { kind: 'book-wall', group: 'flavour', pattern: /^bookshop-in-wall/, footprint: true, say: 'paperbacks to the ceiling, two rows deep. the one you want is in the back row' },
        { kind: 'book-stack', group: 'flavour', pattern: /^bookshop-in-shelf/, footprint: true, say: 'travel, cooking, railway timetables from 1987. filed by a system only the owner knows' },
        { kind: 'reading-table', group: 'flavour', pattern: /^bookshop-in-table/, footprint: true, say: 'somebody left a novel open at the last page. you do not look. you look' },
        { kind: 'book-box', group: 'flavour', pattern: /^bookshop-in-pile/, footprint: true, say: "the hundred-yen box. every book in it was somebody's favourite once" },
        // Shinsekai's shooting gallery (issue #474): the pieces on its wall and floor say a line
        { kind: 'shateki-targets', group: 'flavour', pattern: /^shateki-in-targets/, footprint: true, say: 'paper targets, peppered round the edges. every bullseye is as good as new' },
        { kind: 'shateki-prizes', group: 'flavour', pattern: /^shateki-in-prizes/, footprint: true, say: 'the big prizes stand at the back and a cork has never moved one. the caramels fall easily' },
        { kind: 'shateki-rack', group: 'flavour', pattern: /^shateki-in-rack/, footprint: true, say: 'cork rifles, each bent a little its own way. that, you are told, is the game' },
        { kind: 'shateki-crate', group: 'flavour', pattern: /^shateki-in-crate/, footprint: true, say: 'spare prizes in a crate: caramels, a soft toy, more caramels' },
        // San Franbourne's arts centre foyer (issue #502): it sells nothing; the box office, the doors and the posters say a line
        { kind: 'box-office', group: 'flavour', pattern: /^foyer-in-wall-boxoffice/, footprint: true, say: 'tonight is sold out. so is tomorrow. the man behind the glass suggests the year after next' },
        { kind: 'theatre-doors', group: 'flavour', pattern: /^foyer-in-wall-doors/, footprint: true, say: 'through the doors an orchestra is tuning up. it has been tuning up for some time' },
        { kind: 'show-poster', group: 'flavour', pattern: /^foyer-in-wall-poster/, footprint: true, say: 'coming soon: an opera four hours long, a ballet about swans, a man with a ukulele' },
        // Asahikawa Station's hall (issue #502): a concourse where no train stops (#446)
        { kind: 'shut-gate', group: 'flavour', pattern: /^station-gate-shut/, footprint: true, say: 'the gates are shut and the board over them says no service. sapporo is a pleasant walk west' },
        // Shinsekai's shogi parlour (issue #473): the boards, the name tags, the frame and the shelf say a line
        { kind: 'shogi-board', group: 'flavour', pattern: /^shogi-in-board/, footprint: true, say: 'a game left mid-move. the rook is in trouble, and it is somebody else\'s turn' },
        { kind: 'shogi-ranks', group: 'flavour', pattern: /^shogi-in-nameboard/, footprint: true, say: 'wooden name tags in order of rank. the top row has not changed in thirty years' },
        { kind: 'shogi-osho', group: 'flavour', pattern: /^shogi-in-frame/, footprint: true, say: 'osho: the king. shinsekai still sings about the man who played here' },
        { kind: 'shogi-shelf', group: 'flavour', pattern: /^shogi-in-shelf/, footprint: true, say: 'folding boards, pieces worn smooth, and a clock that ticks louder than anyone talks' },
        // Toyama's Glass Art Museum and port tower (issue #516; tools/generate_houses.py MUSEUM, TOWER, LOOKOUT):
        // nothing is sold, the glass, the desk, the view and the board say a line
        { kind: 'glass-boat', group: 'flavour', pattern: /^toyama-museum-in-boat/, footprint: true, say: 'a wooden boat heaped with glass floats, every colour the bay has ever been. it is not for rowing' },
        { kind: 'glass-reeds', group: 'flavour', pattern: /^toyama-museum-in-reeds/, footprint: true, say: 'blue glass reeds growing out of a cedar log, taller than you. they do not sway' },
        { kind: 'glass-work', group: 'flavour', pattern: /^toyama-museum-in-work/, footprint: true, say: 'blown glass under its own small spotlight. the card says: look with your eyes' },
        { kind: 'museum-desk', group: 'flavour', pattern: /^toyama-museum-in-desk/, footprint: true, say: 'a floor guide in four languages. the garden of glass is straight ahead, it says, and it is' },
        { kind: 'port-view', group: 'flavour', pattern: /^toyama-tower-in-window/, footprint: true, say: 'the port below, the bay beyond it, and the tateyama range standing white across the water' },
        { kind: 'tower-board', group: 'flavour', pattern: /^toyama-tower-in-board/, footprint: true, say: 'port observation tower. free. the lift takes its time, and so may you' },
        // Sapporo's Akarenga and Clock Tower (issue #518; tools/generate_houses.py AKARENGA, TOKEIDAI): nothing is
        // sold, the stair, the portraits, the case, the model, the movement, the window and the boards say a line
        { kind: 'akarenga-stair', group: 'flavour', pattern: /^akarenga-in-wall-stair/, footprint: true, say: "the red carpet runs up to the governor's old office. the rope across it says not today" },
        { kind: 'akarenga-portrait', group: 'flavour', pattern: /^akarenga-in-wall-portrait/, footprint: true, say: 'a governor of hokkaido in oils and a gilt frame. the moustache alone took a week to paint' },
        { kind: 'akarenga-case', group: 'flavour', pattern: /^akarenga-in-case/, footprint: true, say: 'a map of hokkaido from 1869, the year it got the name. the coast is right. the middle is a guess' },
        { kind: 'akarenga-model', group: 'flavour', pattern: /^akarenga-in-model/, footprint: true, say: 'the hall in miniature, under glass. the real one took two and a half million red bricks' },
        { kind: 'tokeidai-works', group: 'flavour', pattern: /^tokeidai-in-wall-works/, footprint: true, say: 'brass wheels behind glass, turning since 1881. the weights are wound by hand, twice a week' },
        { kind: 'tokeidai-pendulum', group: 'flavour', pattern: /^tokeidai-in-wall-window/, footprint: true, say: 'through the little window: the pendulum, swinging since 1881. it has never once hurried' },
        { kind: 'tokeidai-board', group: 'flavour', pattern: /^tokeidai-in-wall-board/, footprint: true, say: "built in 1878 as the farm college's drill hall. the clock was added three years later" },
        // Kanazawa's whisky bar (issue #477)
        { kind: 'whisky-cask', group: 'flavour', pattern: /^whisky-in-cask/, footprint: true, say: 'a sherry cask, long since emptied. lean in close and it still smells of raisins' },
        // the Nakamise stall halls of Asakusa (issue #479): the two stalls and the jars say a line
        { kind: 'nakamise-fans', group: 'flavour', pattern: /^nakamise-in-stall-fans/, footprint: true, say: 'folding fans, fox masks and pinwheels. every one of them says asakusa on the back' },
        { kind: 'nakamise-cats', group: 'flavour', pattern: /^nakamise-in-stall-cats/, footprint: true, say: 'a hundred lucky cats wave at you at once. the daruma just stare, one eye still blank' },
        { kind: 'nakamise-senbei', group: 'flavour', pattern: /^nakamise-in-senbei/, footprint: true, say: 'rice crackers in glass jars, brushed with soy sauce. the smell follows you down the street' },
        // the station with the clocks in San Franbourne (issue #246, tools/generate_flinders.py): the clocks on the
        // gate line are a clock (Time Travel), the departures board and the ticket machines say a line
        { kind: 'clock', group: 'clock', pattern: /^flinders-in-clocks/, footprint: true },
        { kind: 'replacement-buses', group: 'flavour', pattern: /^flinders-in-board/, footprint: true, say: 'every line on the board says the same thing: buses replace trains' },
        { kind: 'ticket-machine', group: 'flavour', pattern: /^flinders-in-tickets/, footprint: true, say: 'the machine wants a card you do not have. the card is sold by the machine' },
        // Fukuoka Tower's observation deck (issue #242): the glass, the coin binoculars, the brass map, the padlocks, the sign by the lift
        { kind: 'deck-window', group: 'flavour', pattern: /^deck-in-window/, footprint: true, say: 'the bay, 123 metres down. the glass is very clean and you are very careful not to lean on it' },
        { kind: 'binoculars', group: 'flavour', pattern: /^deck-in-binoculars/, footprint: true, say: 'a hundred yen for two minutes. somebody else\'s two minutes are still running: a ferry, very large' },
        { kind: 'compass', group: 'flavour', pattern: /^deck-in-compass/, footprint: true, say: 'a brass map of the bay with an arrow for north. you are the dot in the middle' },
        { kind: 'padlocks', group: 'flavour', pattern: /^deck-in-locks/, footprint: true, say: 'padlocks in the shape of a heart, each with two names on it. nobody has come back for a key' },
        { kind: 'lift-sign', group: 'flavour', pattern: /^deck-in-lift-sign/, footprint: true, say: 'you are 123 metres up a tower of 234. the other 111 are aerial' },
        // Tsutenkaku in Osaka (issue #519): the sign by the lift on both floors; on the deck, the glass and Billiken
        { kind: 'tower-sign', group: 'flavour', pattern: /^tsutenkaku-in-sign/, footprint: true, say: 'the lift runs between the street and the golden deck, 87 metres up a tower of 103' },
        { kind: 'osaka-view', group: 'flavour', pattern: /^tsutenkaku-in-window/, footprint: true, say: 'osaka, 87 metres down, roofs all the way to the hills. somewhere under them is lunch' },
        { kind: 'billiken', group: 'flavour', pattern: /^tsutenkaku-in-billiken/, footprint: true, say: 'billiken, the god of things as they ought to be. you rub the soles of his feet. they are worn smooth' },
        // Tokyo Tower (issue #500): the sign by the lift on both floors; in Foot Town the souvenir shelves; on the Main Deck the glass, the window in the floor, the shrine
        { kind: 'tokyo-tower-sign', group: 'flavour', pattern: /^tokyo-tower-in-sign/, footprint: true, say: 'the lift runs between foot town and the main deck, 150 metres up a tower of 333' },
        { kind: 'tower-gifts', group: 'flavour', pattern: /^tokyo-tower-in-wall-gifts/, footprint: true, say: 'tower-shaped everything: keyrings, biscuits, a pen with a tower afloat in it. pay at the counter' },
        { kind: 'tokyo-view', group: 'flavour', pattern: /^tokyo-tower-in-window/, footprint: true, say: 'tokyo, 150 metres down: the palace moat, the towers of shinjuku and, on a clear day, fuji' },
        { kind: 'skywalk', group: 'flavour', pattern: /^tokyo-tower-in-skywalk/, footprint: true, say: 'a window in the floor and shiba park straight down through it. your knees have opinions' },
        { kind: 'tower-shrine', group: 'flavour', pattern: /^tokyo-tower-in-shrine/, footprint: true, say: 'tower daijingu, the highest shrine in tokyo. students come up here to pray for high marks' },
        // the gondola at the foot of Osaka's ferris wheel (issue #242): one turn of the wheel and the view (src/ViewRide.js)
        { kind: 'wheel', group: 'ride', pattern: /^wheel-boarding/, footprint: true },
        // inside a pagoda (issue #214): the heart pillar, the Buddhas at its foot, the sutra chests, the thousand Buddhas, the window
        { kind: 'heart-pillar', group: 'flavour', pattern: /^pagoda-in-pillar/, footprint: true, say: 'the heart pillar runs from the ground to the spire and touches no floor. it sways in quakes' },
        { kind: 'four-buddhas', group: 'flavour', pattern: /^pagoda-in-shumidan/, footprint: true, say: 'four small Buddhas sit round the foot of the pillar, one facing each wind' },
        { kind: 'sutra-chests', group: 'flavour', pattern: /^pagoda-in-kyozo/, footprint: true, say: 'chests of sutras tied with cord, labelled in a hand nobody writes any more' },
        { kind: 'thousand-buddhas', group: 'flavour', pattern: /^pagoda-in-senbutsu/, footprint: true, say: 'a wall of tiny gilt Buddhas, a thousand of them. you count eleven and give up' },
        { kind: 'pagoda-window', group: 'flavour', pattern: /^pagoda-in-window/, footprint: true, say: 'through the slats: tiled roofs, then more roofs. the wind is louder up here' },
        // the home city (issue #218)
        { kind: 'clocks', group: 'flavour', pattern: /^sfb-clocks-station/, footprint: true, say: 'everybody meets under the clocks. nobody has ever caught a train here' },
        { kind: 'sea-lions', group: 'flavour', pattern: /^sfb-sea-lions/, footprint: true, say: 'the sea lions bark at you. one of them is eating somebody\'s chips' },
        // Route 12's marker, at both ends of the path between Sapporo and Asahikawa
        { kind: 'route-sign', group: 'flavour', pattern: /^route12-sign/, footprint: true, say: 'route 12. west: sapporo, the clock tower and susukino. east: asahikawa, ramen and the zoo' },
        // the fingerpost inside Karuizawa's gate, at the end of Shinjuku's avenue (#260; #508 names Shinjuku)
        { kind: 'fingerpost', group: 'flavour', pattern: /^karuizawa-fingerpost/, footprint: true, say: 'east, through the gate: Shinjuku, then Tokyo. west, up the road through the larches: Karuizawa' },
        // ...and at the head of its road (issue #262): Shiraito Falls (its rock arms, either side of the pool, which fishes) and the corn stall
        { kind: 'waterfall', group: 'flavour', pattern: /^karuizawa-falls/, footprint: true, say: 'hundreds of white threads slip out of the rock itself. no river above: the mountain just leaks' },
        { kind: 'corn-stall', group: 'flavour', pattern: /^karuizawa-corn-stall/, footprint: true, say: 'corn off the charcoal, brushed with soy sauce. next bus in forty minutes, which is about right' },
        // ...and inside the Ginza's three shops (issue #562): the bakery, the jam shop, the cocktail lounge
        { kind: 'bakery-oven', group: 'flavour', pattern: /^karuizawa-bakery-in-wall-oven/, footprint: true, say: 'the oven door ticks as it cools. the first loaves went in at four this morning' },
        { kind: 'bakery-breads', group: 'flavour', pattern: /^karuizawa-bakery-in-breads/, footprint: true, say: 'baguettes, boules, a walnut loaf still warm. the crust crackles if you listen close' },
        { kind: 'bakery-trays', group: 'flavour', pattern: /^karuizawa-bakery-in-trays/, footprint: true, say: 'a stack of trays and a jar of tongs. you click the tongs twice. everybody does' },
        { kind: 'jam-shelves', group: 'flavour', pattern: /^karuizawa-jam-in-wall/, footprint: true, say: 'strawberry, blueberry, apricot, rhubarb, and one labelled only mountain. you want them all' },
        { kind: 'jam-tasting', group: 'flavour', pattern: /^karuizawa-jam-in-table/, footprint: true, say: 'open jars and very small spoons. you try the apricot. then, to be fair, the others' },
        { kind: 'jam-apples', group: 'flavour', pattern: /^karuizawa-jam-in-apples/, footprint: true, say: 'apples from down the valley, cold and sharp. next month they are jam' },
        { kind: 'jam-postcards', group: 'flavour', pattern: /^karuizawa-jam-in-postcards/, footprint: true, say: 'postcards: the falls, the larches, a chapel in the woods. none of the corn stall' },
        { kind: 'lounge-fire', group: 'flavour', pattern: /^karuizawa-lounge-in-wall-fireplace/, footprint: true, say: 'larch logs, split small. the fire ticks and settles. your face is warm, your back is not' },
        { kind: 'lounge-table', group: 'flavour', pattern: /^karuizawa-lounge-in-table/, footprint: true, say: 'a dish of nuts and a candle between the armchairs. nobody is in a hurry here' },
        // Odori Park in the snow festival (issue #219): the corn tent, the sculptures, the frozen fountain
        { kind: 'corn', group: 'flavour', pattern: /^snowfest-stall-corn/, footprint: true, say: 'grilled corn, butter and soy sauce. the queue starts somewhere behind you' },
        { kind: 'snow-castle', group: 'flavour', pattern: /^snow-sculpture-castle/, footprint: true, say: 'a castle keep carved out of packed snow. the board says please do not climb it' },
        { kind: 'snow-tanuki', group: 'flavour', pattern: /^snow-sculpture-tanuki/, footprint: true, say: 'a snow tanuki in a straw hat. his sake flask has frozen solid' },
        { kind: 'snow-bear', group: 'flavour', pattern: /^snow-sculpture-bear/, footprint: true, say: 'a snow bear with a salmon. he will not finish it before april' },
        { kind: 'fountain', group: 'flavour', pattern: /^odori-fountain/, footprint: true, say: 'the fountain is off for the winter. the lights under the ice are not' },
        // Kansai (issue #255): the fingerposts either side of the seam where Osaka's avenue walks on to Himeji
        { kind: 'fingerpost', group: 'flavour', pattern: /^kansai-fingerpost/, footprint: true, say: 'west: himeji castle and koko-en. east: osaka, dotonbori' },
        // ...the ones either side of the seam where it walks on from Himeji to Okayama (issue #267), and what stands in Okayama
        { kind: 'fingerpost', group: 'flavour', pattern: /^okayama-fingerpost/, footprint: true, say: 'west: okayama, the black castle and korakuen. east: himeji castle, then osaka' },
        { kind: 'momotaro', group: 'flavour', pattern: /^okayama-momotaro/, footprint: true, say: 'momotaro the peach boy, with his dog, monkey and pheasant. the ogres never stood a chance' },
        { kind: 'bizen-stall', group: 'flavour', pattern: /^okayama-bizen-stall/, footprint: true, say: 'bizen ware: no glaze, two weeks in the kiln, no two alike. beer tastes better from it, they say' },
        { kind: 'crane', group: 'flavour', pattern: /^okayama-crane/, footprint: true, say: 'a red-crowned crane. it looks at you, then at the pond, and chooses the pond' },
        { kind: 'mound', group: 'flavour', pattern: /^okayama-mound/, footprint: true, say: 'yuishinzan: six metres of hill, heaped up so a lord could look down on his own garden' },
        // ...the ones either side of the seam where Osaka's avenue walks on to Nara (issue #268), and what stands in Nara
        { kind: 'fingerpost', group: 'flavour', pattern: /^nara-fingerpost/, footprint: true, say: 'west: osaka, dotonbori. east: nara, the great buddha and the deer' },
        { kind: 'deer', group: 'flavour', pattern: /^nara-deer-(doe|stag)/, footprint: true, say: 'a deer, resting. it has seen ten thousand visitors today and you are not the interesting one' },
        { kind: 'deer-bow', group: 'flavour', pattern: /^nara-deer-bow/, footprint: true, say: 'the deer bows. it wants a cracker. it bows again, lower, and stands on your foot' },
        { kind: 'senbei-stall', group: 'flavour', pattern: /^nara-senbei-stall/, footprint: true, say: 'deer crackers, 200 yen a stack. every deer in the park knows the sound of the paper band' },
        { kind: 'stone-lantern', group: 'flavour', pattern: /^nara-stone-lantern/, footprint: true, say: 'a stone lantern, furred with moss. there are two thousand along this path, each one given by somebody' },
        { kind: 'nandaimon', group: 'flavour', pattern: /^nara-nandaimon/, footprint: true, say: 'the great south gate. two wooden guardians, eight metres tall, glare out of the dark either side' },
        { kind: 'great-buddha-hall', group: 'flavour', pattern: /^nara-daibutsuden/, footprint: true, say: 'the great buddha hall. fifteen metres of bronze sit inside, and a pillar with a hole the size of his nostril' },
        { kind: 'torii', group: 'flavour', pattern: /^nara-kasuga-torii/, footprint: true, say: 'the vermilion gate of kasuga taisha. the deer walk through without bowing' },
        // Lake Biwa (issue #380). The torii stands in the lake: nothing beside it is stood on, so it has no line
        { kind: 'fingerpost', group: 'flavour', pattern: /^biwa-fingerpost/, footprint: true, say: 'north: lake biwa, otsu and the cycle path round the lake. south: nara, the deer and the great buddha' },
        { kind: 'hikone-keep', group: 'flavour', pattern: /^biwa-hikone-keep/, footprint: true, say: 'hikone castle. one of twelve keeps left from the age of castles, said to have come here in pieces from otsu' },
        { kind: 'tunnel', group: 'flavour', pattern: /^biwa-tunnel/, footprint: true, say: 'a road tunnel through the hill. no pavement, no shoulder, and something is moving on the roof' },
        { kind: 'monkey', group: 'flavour', pattern: /^biwa-monkey/, footprint: true, say: 'a monkey. it looks at your bag, then at you, then at your bag' },
        { kind: 'cycle-sign', group: 'flavour', pattern: /^biwa-cycle-sign/, footprint: true, say: 'biwaichi: once round the lake, 200 kilometres. keep the water on your left' },
        { kind: 'station-sign', group: 'flavour', pattern: /^biwa-station-sign/, footprint: true, say: 'omi-takashima. the next train is in fifty minutes. there is no bicycle shop' },
        // inside Hikone's keep (issue #523; tools/generate_houses.py HIKONE, build_keep): nothing is sold
        { kind: 'hikone-armour', group: 'flavour', pattern: /^biwa-keep-in-armour/, footprint: true, say: "red lacquer from horns to shins: the ii clan's armour. the red devils of hikone, all dressed alike" },
        { kind: 'hikone-banner', group: 'flavour', pattern: /^biwa-keep-in-banner/, footprint: true, say: 'the ii banner: a gold well-curb on red. it went first into the fight at sekigahara' },
        { kind: 'hikone-beam', group: 'flavour', pattern: /^biwa-keep-in-wall-beam/, footprint: true, say: 'a pine trunk used as it grew, bend and all. no two beams in this keep are the same shape' },
        { kind: 'hikone-loophole', group: 'flavour', pattern: /^biwa-keep-in-wall-loophole/, footprint: true, say: 'a gun port, plastered over on the outside. from the foot of the hill the wall looks blind' },
        { kind: 'lake-view', group: 'flavour', pattern: /^biwa-keep-in-window/, footprint: true, say: 'lake biwa, shore to shore. the hira range beyond the water, and a red torii standing in it' },
        // ...and the people folded double at the waist on its pavements: one line each
        // an underground arcade's other fronts and furniture
        { kind: 'bookshop', group: 'flavour', pattern: /^chika-shop-books/, footprint: true, say: 'this week\'s manga, tied shut with string. everyone is reading them standing up anyway' },
        { kind: 'florist', group: 'flavour', pattern: /^chika-shop-flowers/, footprint: true, say: 'tulips in february. down here it is always spring' },
        { kind: 'shutter', group: 'flavour', pattern: /^chika-shop-shutter/, footprint: true, say: 'the shutter is down. the notice says tenant wanted' },
        { kind: 'gacha', group: 'flavour', pattern: /^chika-gacha/, footprint: true, say: 'capsule toys, three hundred yen a turn. the one you want is always at the bottom' },
        { kind: 'floor-map', group: 'flavour', pattern: /^chika-map/, footprint: true, say: 'you are here. so, apparently, is everything else' },
        { kind: 'leaner', group: 'flavour', pattern: /^sfb-lean-a/, footprint: true, say: 'he has been like this since tuesday' },
        { kind: 'leaner', group: 'flavour', pattern: /^sfb-lean-b/, footprint: true, say: 'still standing. technically' },
        { kind: 'leaner', group: 'flavour', pattern: /^sfb-lean-c/, footprint: true, say: 'three trams have come and gone. he was not waiting for one' },
        { kind: 'leaner', group: 'flavour', pattern: /^sfb-lean-d/, footprint: true, say: 'his slurpee melted hours ago. he has not spilled a drop' },
        // a 7-Eleven's fixtures that sell nothing (issue #221)
        { kind: 'atm', group: 'flavour', pattern: /^konbini-atm/, footprint: true, say: 'the cash machine speaks four languages. your card speaks none of them' },
        { kind: 'copier', group: 'flavour', pattern: /^konbini-copier/, footprint: true, say: 'the copier also sells concert tickets. none for tonight' },
        { kind: 'magazines', group: 'flavour', pattern: /^konbini-magazines/, footprint: true, say: 'this week\'s manga, thick as a brick and taped shut' },
        { kind: 'ice-cream', group: 'flavour', pattern: /^konbini-freezer/, footprint: true, say: 'ice cream, whatever the season. the lid is cold enough to stick to' },
        { kind: 'sundries', group: 'flavour', pattern: /^konbini-gondola-daily/, footprint: true, say: 'umbrellas, socks, phone chargers. everything you forgot to pack' },
        // the Don Quijote stores (issues #373, #430): the gondolas and racks, the bargain wagons, the pallets of stock
        // and the patrol lamps sell nothing
        { kind: 'stacked-goods', group: 'flavour', pattern: /^don-takote-goods/, footprint: true, say: 'stacked to the ceiling: socks, rice cookers, a horse mask. somewhere in here is what you came for' },
        { kind: 'bargain-wagon', group: 'flavour', pattern: /^don-takote-wagon/, footprint: true, say: 'the bargain wagon. everything in it is 99 yen and none of it is what you came in for' },
        { kind: 'pallet', group: 'flavour', pattern: /^don-takote-pallet/, footprint: true, say: 'cases of tea on a pallet, still in their wrap. cheaper by the twenty-four' },
        { kind: 'patrol-lamp', group: 'flavour', pattern: /^don-takote-beacon/, footprint: true, say: 'a red lamp going round over a sign that says SALE. the store jingle starts again. it never stopped' },
        // the Devhouses (issue #69). Not the tables or the chairs: you walk round them all day
        { kind: 'locked-door', group: 'flavour', pattern: /^devhouse-door/, footprint: true, say: 'locked. whoever lives behind it is not one of us' },
        { kind: 'bath', group: 'flavour', pattern: /^devhouse-bath/, footprint: true, say: 'the bath is full and hot. somebody has called it for after dinner' },
        { kind: 'washer', group: 'flavour', pattern: /^devhouse-washer/, footprint: true, say: 'forty minutes left on the wash. it has said so for an hour' },
        { kind: 'goldfish', group: 'flavour', pattern: /^devhouse-water-bowl/, footprint: true, say: 'two goldfish in a stone bowl. they have seen every stand-up this trip and have no notes' },
        { kind: 'bunk', group: 'flavour', pattern: /^devhouse-bunk/, footprint: true, say: 'the top bunk was claimed on day one. the bottom one was what was left' },
        // the house guestbook on a table in each Devhouse (#561): online it opens the house's signature book
        // (OnlineSeam.call('bump')); offline, or with the server away, it says its line
        { kind: 'house-book', group: 'social', pattern: /^devhouse-guestbook/, footprint: true, say: 'the house guestbook, open on the table. the last page is still blank' },
        // a station's stamp for the stamp rally (#561): a bump collects the day's stamp (src/Rally.js, both sites)
        { kind: 'stamp-stand', group: 'rally', pattern: /^station-stamp-stand/, footprint: true },
        // a shrine hall's rack of ema (#561): online it opens the wall of plaques other players hung; offline its line
        { kind: 'ema', group: 'social', pattern: /^shrine-in-ema/, footprint: true, say: 'wooden plaques, each one a wish. the ink on the newest is still wet' },
    ],

    match(key, roomConfig, venues) {
        const interior = !!roomConfig.interior;
        const konbini = interior && roomConfig.shopEnabled !== false;
        const venue = interior && venues && venues[roomConfig.shopMenu] ? roomConfig.shopMenu : null;
        for (const rule of Interactions.RULES) {
            if (rule.room === 'konbini' && !konbini) continue;
            if (rule.room === 'venue' && !venue) continue;
            if (rule.room === 'office' && !roomConfig.office) continue;
            if (!rule.pattern.test(key)) continue;
            const hit = { kind: rule.room === 'venue' ? venue : rule.kind, group: rule.group, footprint: !!rule.footprint };
            if (rule.say) hit.say = rule.say;
            return hit;
        }
        return null;
    },

    all(room, roomConfig, opts) {
        const { sizeOf, venues, group } = opts || {};
        const found = [];
        const dg = roomConfig.drinkingGame;
        if (dg && (!group || group === 'drinking-game')) {
            for (const [x, y] of (dg.triggerCells || [])) {
                found.push({ kind: 'drinking-game', group: 'drinking-game', x, y, w: 1, h: 1 });
            }
        }
        // a room uses a few hundred sprite keys for its thousands of tiles:
        // each key is matched against the rules once
        const hits = new Map();
        for (const layer of (room.layers || [])) {
            for (const xy in (layer.tiles || {})) {
                const key = layer.tiles[xy];
                let hit = hits.get(key);
                if (hit === undefined) hits.set(key, hit = Interactions.match(key, roomConfig, venues));
                if (!hit || (group && hit.group !== group)) continue;
                const [x, y] = xy.split(',').map(Number);
                const [w, h] = hit.footprint && sizeOf ? sizeOf(key) : [1, 1];
                const one = { kind: hit.kind, group: hit.group, key, x, y, w, h };
                if (hit.say) one.say = hit.say;
                found.push(one);
            }
        }
        return found;
    },

    find(room, roomConfig, gridX, gridY, opts) {
        return Interactions.all(room, roomConfig, opts).find(i =>
            gridX >= i.x && gridX < i.x + i.w && gridY >= i.y && gridY < i.y + i.h) || null;
    },

    /**
     * Every interactive cell of a room: Map "x,y" -> the interactions covering
     * that cell (footprints expanded), in all() order. Built once per room
     * load (RoomManager.interactionAt) so a bump is one lookup, not a scan of
     * every tile in the room (issue #145).
     */
    index(room, roomConfig, opts) {
        const cells = new Map();
        for (const i of Interactions.all(room, roomConfig, opts)) {
            for (let y = i.y; y < i.y + i.h; y++) {
                for (let x = i.x; x < i.x + i.w; x++) {
                    const list = cells.get(x + ',' + y);
                    if (list) list.push(i); else cells.set(x + ',' + y, [i]);
                }
            }
        }
        return cells;
    },

    /** find() against an index(): the first interaction on the cell (of `group`, when given), or null. */
    lookup(index, gridX, gridY, group) {
        const list = index.get(gridX + ',' + gridY);
        if (!list) return null;
        return (group ? list.find(i => i.group === group) : list[0]) || null;
    },
};

if (typeof window !== 'undefined') window.Interactions = Interactions;
