"""Suggest WeiloX integration points from sanitized local JSON shapes. Never print values."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
RULES = {
    'search suggestions autocomplete keyword 搜索 联想': 'search getSearchSuggestions supportedSearchType customSearchTypes',
    'song songs music tracks track duration artwork explicit genre 歌曲 曲目': 'MusicItem.artists MusicItem.albumId MusicItem.artwork MusicItem.duration MusicItem.trackNumber MusicItem.discNumber MusicItem.year MusicItem.genres MusicItem.isExplicit MusicItem.recommendReason',
    'artist artists singer singers ar 歌手': 'MusicItem.artists getArtistInfo getArtistWorks getArtistSections getArtistSectionItems ArtistInfoResult.biography ArtistInfoResult.heroImages ArtistInfoResult.topSongs ArtistInfoResult.latestRelease ArtistInfoResult.similarArtists ArtistItem.avatar ArtistItem.albumCount',
    'album albums al copyright label publisher explicit 专辑 版权 厂牌': 'getAlbumInfo getAnimatedArtwork AlbumItem.releaseTypes AlbumItem.description AlbumItem.date AlbumItem.songCount AlbumItem.durationSec AlbumItem.genres AlbumItem.isExplicit AlbumItem.copyright AlbumItem.recordLabel AlbumItem.releaseVersion AlbumItem.catalogNumber AlbumItem.discTitles AlbumItem.musicBrainzId',
    'playlist playlists sheet sheets 歌单': 'getMusicSheetInfo SheetItem.createUserName SheetItem.isPrivate SheetItem.group',
    'recommend recommended discovery banners shelves home 推荐 首页': 'getHomeSections PluginHomeSectionsResult.heroItems getRecommendSheetTags getRecommendSheetsByTag',
    'rank charts chart toplist top 榜单': 'getTopLists getTopListDetail',
    'library sections favorites 资料库 收藏': 'librarySections getLibrarySections getLibrarySectionItems checkCollectionSaved',
    'share shareurl link 分享': 'getShareLink MusicItem.shareUrl importMusicItem importMusicSheet',
    'stream playable audio playurl musicurl playback hls dash url 播放': 'getMediaSource getPlaybackContinuation MediaSourceResult.streamFormat MediaSourceResult.cacheIdentityKey MediaSourceResult.isPreview MediaSourceResult.expiresInSec MediaSourceResult.allowDownload requestHeaders',
    'qualities quality bitrate br sampleRate sampleRateHz bitDepth lossless flac 音质': 'getAvailableQualities MusicItem.qualities MediaSourceResult.bitrateBps MediaSourceResult.sampleRateHz MediaSourceResult.bitDepth',
    'lyrics lyric lrc yrc tlyric translation words lines ruby furigana romaji 歌词 翻译': 'getLyric LyricResult.lines StructuredLyricLine.words StructuredLyricWord.ruby StructuredLyricWord.romanization StructuredLyricLine.translation',
    'account login user profile me 账号 用户': 'getAuthStatus webAuth qrAuth userVariables getUserPlaylists getUserSavedAlbums getUserFollowedArtists',
    'liked likes likedSongs 喜欢': 'getUserLikedSongIds getUserLikedSongs',
    'recent history scrobble 最近': 'getUserRecentSongs scrobble',
    'daily dailySongs dailyPlaylists 每日推荐': 'getDailyRecommendSongs getDailyRecommendPlaylists',
    'fm radio 电台': 'getPersonalFm',
    'queue currentIndex positionMs continuation 队列': 'getPlayQueue getPlaybackContinuation MusicItem.expandAlbumOnSinglePlay RemotePlayQueueResult.currentIndex RemotePlayQueueResult.positionMs',
    'podcast podcasts episodes episode 播客 单集': 'getPodcastInfo getPodcastEpisodes getUserSubscribedPodcasts getRecommendPodcasts PodcastEpisodeItem.episodeDescription PodcastEpisodeItem.publishedAtEpochMs',
}
SENSITIVE = re.compile('token|cookie|password|secret|authorization|signature|privatekey|apikey|payload|headers', re.I)


def fields(value, prefix=''):
    if isinstance(value, dict):
        for k, child in value.items():
            if re.fullmatch(r'[^\W\d][\w-]{0,63}', k) and not SENSITIVE.search(k):
                path = prefix + '.' + k if prefix else k
                yield path
                yield from fields(child, path)
    elif isinstance(value, list):
        for child in value:
            yield from fields(child, prefix + '[]')


def inventory(samples, contract=None):
    paths = set()
    for sample in samples:
        if sample.stat().st_size > 2_000_000:
            raise ValueError('Use a small sanitized sample')
        paths.update(fields(json.loads(sample.read_bytes())))
    matrix = (ROOT / 'docs/device/hooks.md').read_text(encoding='utf8')
    hooks = dict(re.findall(r'^\| ([\w.]+) \| ([AWHPSB–]+) \|', matrix, re.M))
    exports = None
    if contract:
        report = json.loads(contract.read_bytes())
        if report.get('status') != 'succeeded' or not report.get('steps'):
            raise ValueError('Expected successful SDK contract JSON')
        exports = {s['hookName'] for s in report['steps'] if s.get('hookName') and s['status']=='passed'}
    groups = []
    remaining = paths.copy()
    for words, targets in RULES.items():
        terms = set(words.lower().split())
        matches = sorted(p for p in paths if terms.intersection(re.split(
            r'[_-]', re.sub(r'([a-z])([A-Z])', r'\1_\2', p.split('.')[-1]).lower()) +
            [p.split('.')[-1].lower()]))
        if matches:
            remaining.difference_update(matches)
            groups.append(dict(topic=words.split()[0], paths=matches, candidates=targets.split()))
    return dict(groups=groups, unclassified=sorted(remaining),
                hooks={k:dict(flags=v, exported=None if exports is None else k in exports,
                              decision='review', evidence='') for k,v in hooks.items()})


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('samples', type=Path, nargs='+')
    cli.add_argument('--contract', type=Path)
    cli.add_argument('--out', type=Path, help='New private file outside plugin/')
    args = cli.parse_args()
    data = inventory(args.samples, args.contract)
    if args.out:
        with args.out.open('x', encoding='utf8') as out:
            json.dump(data, out, ensure_ascii=False, indent=2)
    for group in data['groups']:
        missing = [k for k in group['candidates'] if data['hooks'].get(k, {}).get('exported') is False]
        print(group['topic'], group['paths'][0], '→', ' '.join(group['candidates'][:4]),
              'missing exports: ' + ', '.join(missing) if missing else '')
    print(len(data['unclassified']), 'other paths;', len(data['hooks']), 'hooks to review')
