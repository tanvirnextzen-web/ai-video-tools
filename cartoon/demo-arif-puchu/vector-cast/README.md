# Vector cast candidate — old illustrated → new code (animeStudio)

Status: candidate only. NOT locked, old reference NOT replaced. Tanvir lock bolle tobei lock.
Sheet: sheet.jpg (old vs new side by side). Movement: test.mp4 5s walk/talk/reaction.
Kits: arif/puchu/ma/karim/rasel/mitu/bhulu .toon.json, gen-cast.ts regenerable.

## Engine code change (packages/kit)
- look.ts: hair "curly" + saree {color,border} fields.
- cartoon/model.ts: curly = short bumpy cap close to head (perm-er boro afro na);
  saree pallu = diagonal drape torso-te gold border shoho, skirt hem-e border.
- cartoon/build.ts: saree dress-e short sleeve (sleeveless na), palette saree/sareeBorder.
Movement untouched: walk/blink/viseme mouth/grab IK engine-er-i.

## Per character honest gap
- Arif: curly cap ache kintu illustrated curl-er moto alada alada guchho na, ektu smooth cap;
  coral tee ekta yellow stripe, navy shorts, white socks, blue sneakers mileche.
- Puchu: orange tabby, white chest/socks/tail-tip, green eye, pink nose/inner ear;
  kintu body lomba realistic biral, chibi gol na. Quadruped thik ache.
- Ma: bun choto, teal saree + pallu diagonal + gold border ache, sleeve ache;
  kintu figure lomba soru, illustrated Ma-r moto norom gol na.
- Karim: green checks, mustache, blue lungi mileche; gamchha kandhe jhulano na,
  sweater-knot style laal V — gamchha hisebe durbol.
- Rasel: backwards blue cap (front view-te peak pichone, profile-e bojha jay), green tee.
- Mitu: braids = duita soja lock pink tip shoho, benir pakano bhaj nai; yellow frock soru.
- Bhulu: brown, cream chest/paws/muzzle, red collar+tag; kaan floppy holeo choto,
  body lomba, illustrated Bhulu-r moto gol chubby na.
- Sobai: flat vector look, illustrated shading/detail nai — movement-er binimoye look compromise.

## Machine
VM only. Cast gen ~32s + regen, sheet frame render ~3s/char, test video 854x480 VM workers=3 render 201s (1280 VM try slow bole kill). Frame-check: walk position bodleche, Arif talk mouth, Ma/Mitu joy reaction; seshe Rasel/Bhulu Arif/Puchu-r kache ghese overlap — staging tight, kit-er dosh na.
InstaBox/Home PC use hoyni. No post.
