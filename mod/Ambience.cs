namespace Emberburrow;

public sealed partial class Valbois
{
    // The original bank already contains the brook, the mine draft and three
    // bird recordings. Keep their levels well below dialogue and combat cues.
    private ModContext audioContext;
    private SoundLoop water, wind, ash;
    private int nextBird, birdIndex;
    // PlayEffectAt and PlayLoop share the 1.0.6 audio decoder cache. A stopped
    // silent handle starts decoding without occupying an effects channel when
    // the first step, mirror crossing or mechanism needs its sound.
    private void PrepareSounds()
    {
        string[] cues = ["miroir", "lantern", "essieu", "vapeur", "ecluse", "prisme", "lueur", "cristal", "glas", "miaou"];
        foreach (var cue in cues)
        {
            var handle = Game.Sound.PlayLoop(audioContext, FileAt($"sounds/{cue}.wav"), volume: 0, once: true);
            if (handle == null) LogWarning($"Missing cue {cue}.");
            handle?.Stop(0);
        }
    }
    private void EnvironmentSound()
    {
        bool village = (floor == 0 || Wild && !Works) && !Shadow;
        bool quiet = busy || music;
        int y = FeetY;
        float stream = village ? Math.Clamp(1 - Math.Abs(y - 229) / 150f, 0, 1) * .102f :
            area.Zone == 2 ? .058f + .035f * Math.Clamp(1 - Math.Abs(y - 330) / 125f, 0, 1) : 0;
        float draft = village ? 0 : area.Zone is 3 or 4 ? .061f : .038f;
        if (quiet) { stream *= .42f; draft *= .42f; }
        void Mix(ref SoundLoop loop, string name, float volume, float pan)
        {
            if (volume <= 0)
            {
                loop?.Stop(.48); loop = null;
                return;
            }
            loop ??= Game.Sound.PlayLoop(audioContext, FileAt($"sounds/{name}.wav"), volume: 0);
            if (loop == null) return;
            loop.Volume = volume; loop.Pan = pan;
        }
        Mix(ref ash, "cendres", Shadow ? (quiet ? .074f : .195f) : 0, MathF.Sin(frame / 140f) * .23f);
        Mix(ref water, "stream", stream, Math.Clamp((330 - FeetX) / 510f, -.48f, .48f));
        Mix(ref wind, "wind", draft, MathF.Sin(frame / 175f) * .24f);
        if (village && !quiet && frame >= nextBird)
        {
            string name = birdIndex == 0 ? "birds" : "birds" + birdIndex;
            float pan = birdIndex == 1 ? .4f : -.33f;
            Game.Sound.PlayEffectAt(FileAt($"sounds/{name}.wav"), pan, .088f);
            nextBird = frame + 982 + birdIndex * 186;
            birdIndex = (birdIndex + 1) % 3;
        }
    }
    private void Quiet()
    {
        ash?.Stop(.3); ash = null;
        wind?.Stop(.3); wind = null;
        water?.Stop(.3); water = null;
        nextBird = frame + 55;
    }
}
