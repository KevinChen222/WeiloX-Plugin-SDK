# Protocol 1 · Hook matrix / 钩子矩阵

Host ee3b74c3 · PluginTestHookCatalog + AppPluginTest*Hooks. Each row has contract.hook.NAME (export) and runtime.hook.NAME (call), except LX where the IDs are contract.lx.ACTION and runtime.lx.ACTION. No per-hook integration case. See plugin.test.catalog and plugin.test.schema on the target for live support. Missing export → skip, missing seed → skipped, missing authorization → denied or blocked. A registered case can still be unavailable.

每行对应契约导出和运行时调用两层。实际可用性以目标机目录为准。没有逐钩子的集成用例。别名 getShareUrl 对应 getShareLink。参数列列出常用种子，优先使用同次运行的 entityRef。所有用例需要 plugin_test_read。

A = account / 登录 · H = human / 人工 · W = mutation / 有副作用 · P = playlist_write · B = plugin_test_playback · S = seed / 前置数据 · – = no catalog flag / 目录无标记。

| Hook | Flags | Inputs / 种子 | Expected / 目标 |
|---|---|---|---|
| search | – | query,type,page | Search catalog entities across supported search types |
| getSearchSuggestions | – | query | Fetch keyword autocomplete suggestions |
| getRecommendSheetTags | – | - | Fetch curated playlist tag groups |
| getRecommendSheetsByTag | S | tagId,page | List recommended playlists for a tag |
| getTopLists | – | - | Fetch top chart groups |
| getTopListDetail | S | playlistId,page | Fetch tracks inside a chart entry |
| getAlbumInfo | S | albumId,page | Fetch album metadata and tracks |
| getMusicSheetInfo | S | playlistId,page | Fetch playlist metadata and tracks |
| getArtistWorks | S | artistId,type,page | Paginate artist songs and albums |
| getArtistInfo | S | artistId | Fetch artist biography, portrait, hero images, and similar artists |
| getArtistSections | S | artistId | Fetch declarative artist page sections and curated highlights |
| getArtistSectionItems | S | artistId,sectionId,itemType,page,cursor | Paginate items inside a declarative artist page section |
| importMusicSheet | S | urlLike | Import playlist from share URL or identifier |
| importMusicItem | S | urlLike | Import single track from share URL or identifier |
| getShareLink | S | id,itemType | Resolve external HTTP(S) share link |
| getMediaSource | S | songId,quality | Resolve stream URL/format/headers/DRM/SABR config |
| acquireDrmLicense | S | songId,challenge | Exchange MediaDrm song license challenge |
| getLyric | S | songId | Fetch structured, YRC, LRC, or translated lyrics |
| getAvailableQualities | S | songId | Query track-level available quality tiers |
| getAuthStatus | – | - | Query current login status and sanitized account profile |
| logout | AHW | - | Sign out active plugin account session |
| qrAuth.createQr | H | - | Create QR code login session token |
| qrAuth.pollQr | HS | qrSession | Poll QR code authorization status |
| getUserPlaylists | A | - | List signed-in user playlists |
| getUserLikedSongs | A | page | Paginate signed-in user liked songs |
| getUserLikedSongIds | A | - | Fetch signed-in user liked song IDs |
| getUserSavedAlbums | A | page | Paginate saved albums |
| getUserFollowedArtists | A | page | Paginate followed artists |
| getUserRecentSongs | A | limit | Fetch recent play history songs |
| getDailyRecommendSongs | A | - | Fetch personalized daily recommended tracks |
| getDailyRecommendPlaylists | A | - | Fetch personalized daily recommended playlists |
| getPersonalFm | A | - | Fetch personal radio/FM tracks |
| getPlayQueue | A | - | Read cross-device remote play queue snapshot |
| setSongLiked | AWPS | songId,liked | Toggle liked status on a track |
| setSongRating | AWPS | songId,rating | Set or clear 1..5 star rating on a track |
| savePlayQueue | AWPS | songId,positionMs | Persist local play queue snapshot remotely |
| checkCollectionSaved | AS | targetId,collectionType | Check whether a collection is saved or subscribed |
| setCollectionSaved | AWPS | targetId,collectionType,saved | Subscribe or unsubscribe a collection |
| createPlaylist | AWPS | title,isPrivate | Create a remote playlist |
| deletePlaylist | AWPS | playlistId | Delete a remote playlist |
| addSongsToPlaylist | AWPS | playlistId,songId | Add tracks to a remote playlist |
| removeSongsFromPlaylist | AWPS | playlistId,songId | Remove tracks from a remote playlist |
| renamePlaylist | AWPS | playlistId,newTitle | Rename a remote playlist |
| reorderPlaylistTracks | AWPS | playlistId,fromIndex,toIndex | Reorder tracks inside a remote playlist |
| getPodcastInfo | S | podcastId,page | Fetch podcast metadata and paginated episodes |
| getPodcastEpisodes | S | podcastId,page | Fetch paginated episodes for a podcast |
| getUserSubscribedPodcasts | A | page | List signed-in user subscribed podcasts |
| getRecommendPodcasts | – | page | List recommended podcasts |
| getLibrarySections | – | - | Fetch dynamic custom Library section specs |
| getLibrarySectionItems | S | sectionId,itemType,page | Paginate items inside a custom Library section |
| getHomeSections | – | - | Fetch declarative Home shelf composition |
| getCoverArt | S | coverArtId,sizePx | Resolve opaque cover art ID to URL, headers, or fallback candidates |
| getAnimatedArtwork | S | albumId | Resolve optional animated album artwork video URLs, headers, and cache policy |
| getPlaybackContinuation | S | songId,entryPoint,maxItems | Resolve ordered continuation tracks and optional source context after playing a single song |
| scrobble | AWBS | songId,submission | Submit now-playing, threshold, track-end, or podcast progress scrobble events with playback metrics and source context (supports scrobblePolicy) |
| getSimilarSongs | S | songId,count | Fetch songs similar to a seed track |
| getRandomSongs | – | size,genre,musicFolderId | Fetch random discovery songs from the catalog |
| updatePlaylistMetadata | AWPS | playlistId,title,isPrivate | Update playlist title, description, or visibility |
| replacePlaylistTracks | AWPS | playlistId,songIds | Atomically replace playlist track list |
| listShares | A | - | List user-created remote share links |
| deleteShare | AWPS | shareId | Delete a remote share link by ID |
| getMusicFolders | – | - | List server music folders for catalog sync scoping |
| getGenres | – | - | List server genres with track/album counts |
| syncCatalogPage | – | scope,cursor,limit | Paginate full catalog mirror data (CatalogSyncFacet) |
| lx.musicUrl | S | song, quality | Enhancer stream |
| lx.lyric | S | song | Enhancer lyrics |
