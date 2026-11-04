"""Fetch a subset of the USC 75-Speaker Speech MRI database (Lim et al. 2021, figshare 13725546, open): mid-sagittal
rtMRI videos (83 fps, 84x84, 2.4 mm pixels, with denoised audio) of the VCV lists, read by HTTP range from the 2.5 GB
video-only zip (pip install remotezip), plus the subject sheet and the stimulus deck.
Usage: python3 tools/fetch_usc75.py [OUT_DIR] [SUBJECT ...]   (default /home/claude/data/usc75, men sub004 sub006 sub009)
VCV lists (Stimuli.pptx): vcv1 aCa uCu iCi for p t k b d g; vcv2 th s sh m n l; vcv3 f v r h w y.
"""
import os, sys, subprocess, urllib.request

ZIP = 'https://ndownloader.figshare.com/files/26416990'
META = {'Subjects.xlsx': 'https://ndownloader.figshare.com/files/26388174',
        'Stimuli.pptx': 'https://ndownloader.figshare.com/files/26388151'}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/data/usc75'
    subs = sys.argv[2:] or ['sub004', 'sub006', 'sub009']
    os.makedirs(out, exist_ok=True)
    for n, u in META.items():
        p = os.path.join(out, n)
        if not os.path.exists(p):
            urllib.request.urlretrieve(u, p)
    from remotezip import RemoteZip
    z = RemoteZip(ZIP)
    for s in subs:
        for k in ('01_vcv1', '02_vcv2', '03_vcv3'):
            n = '%s/2drt/video/%s_2drt_%s_r1_video.mp4' % (s, s, k)
            if not os.path.exists(os.path.join(out, n)):
                z.extract(n, out)
            mp4 = os.path.join(out, n)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-ac', '1', '-ar', '22050', mp4[:-4] + '.wav'], check=True)
    print('done', out)


if __name__ == '__main__':
    main()
