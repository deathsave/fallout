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
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

lines='karma|Choose your karma.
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

while IFS='|' read -r name text; do
  [ $# -gt 0 ] && [[ " $* " != *" $name "* ]] && continue
  say -v "$VOICE" -r "$RATE" -o "$tmp/$name.aiff" "$text" || exit 1
  ffmpeg -nostdin -v error -y -i "$tmp/$name.aiff" -af \
    "silenceremove=start_periods=1:start_threshold=-50dB,highpass=f=300,lowpass=f=3800,acompressor=threshold=-20dB:ratio=5:makeup=3,loudnorm=I=-15:TP=-1.5,volume=7dB,alimiter=limit=0.89:level=false" \
    -ar 44100 -ac 1 -b:a 96k "sounds/voice/callout_$name.mp3" || exit 1
  echo "callout_$name.mp3: $text"
done <<< "$lines"
