#!/bin/bash
# Makes the spoken callouts, sounds/voice/callout_*.mp3 (modes/callouts),
# with a macOS voice put through an old radio. Needs a Mac and ffmpeg.
# To use recorded lines instead, replace the mp3s and don't run this.
#
#   tools/gen_callouts.sh              all of them
#   tools/gen_callouts.sh seal vault   just these
#   VOICE=Samantha tools/gen_callouts.sh

cd "$(dirname "$0")/.." || exit 1
VOICE=${VOICE:-Daniel}
RATE=${RATE:-185}
GOOD_VOICE=${GOOD_VOICE:-Reed (English (US))}
GOOD_RATE=${GOOD_RATE:-195}
EVIL_VOICE=${EVIL_VOICE:-Rocko (English (US))}
EVIL_PITCH=${EVIL_PITCH:-.86}     # below 1 is deeper, and slower
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

lines='companion|Choose your companion.
quest_lit|Quest ready. Shoot the left ramp.
quest_scoop|Quest ready. Shoot the left ramp, or the scoop.
motel|The Roach Motel is open. Shoot the scoop.
vending|Vending machine open. Shoot the scoop.
great_war|The Great War is ready. Shoot the scoop.
hoover_dam|Hoover Dam is ready. Shoot the scoop.
hunt|Creature sighted. Shoot the red crosshairs.
alpha|Deathclaw Alpha! Knock down the three bank.
cracked|Armor cracked! Shoot any ramp.
ball_1|Ball one locked.
ball_2|Ball two locked.
vault|Vault multiball! Shoot the ramps.
seal|Seal the vault! Shoot the vault.
mutation|Mutation multiball! Spin the right spinner.
jackpot|Jackpot is lit. Shoot any ramp.
super_scoop|Super jackpot! Shoot the scoop.
stimpak|Stim pack ready.
extra_ball|Extra ball!
ten_seconds|Ten seconds.'
# GOOD's are a radio host's, EVIL's a raider's (in double quotes: they have
# apostrophes)
lines="$lines
good_chosen|Good company. The wasteland needs a hero.
evil_chosen|Bad company, huh? Now we're talking.
good_ball|Dust yourself off. People are counting on you.
evil_ball|Get up, scum. We're not done yet.
good_quest|Keep fighting the good fight!
evil_quest|Nice work. Now where's my cut?
good_hunt|The wasteland is a little safer tonight.
evil_hunt|Ha! Skin it, and sell it.
good_vats|Now that is some fine shooting.
evil_vats|Ha ha! Loot the bodies.
good_alpha|They will be talking about this one for years!
evil_alpha|Who's the monster now?
evil_robbed|Too easy.
evil_busted|Busted! Run!"

while IFS='|' read -r name text; do
  [ $# -gt 0 ] && [[ " $* " != *" $name "* ]] && continue
  voice=$VOICE rate=$RATE pitch=1
  case $name in
    good_*) voice=$GOOD_VOICE rate=$GOOD_RATE ;;
    evil_*) voice=$EVIL_VOICE pitch=$EVIL_PITCH ;;
  esac
  say -v "$voice" -r "$rate" -o "$tmp/$name.aiff" "$text" || exit 1
  ffmpeg -nostdin -v error -y -i "$tmp/$name.aiff" -af \
    "aresample=44100,asetrate=44100*$pitch,aresample=44100,silenceremove=start_periods=1:start_threshold=-50dB,highpass=f=300,lowpass=f=3800,acompressor=threshold=-20dB:ratio=5:makeup=3,loudnorm=I=-15:TP=-1.5,volume=7dB,alimiter=limit=0.89:level=false" \
    -ar 44100 -ac 1 -b:a 96k "sounds/voice/callout_$name.mp3" || exit 1
  echo "callout_$name.mp3: $text"
done <<< "$lines"
