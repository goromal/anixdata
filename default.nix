{ pkgs ? import (fetchTarball "https://github.com/goromal/anixpkgs/archive/refs/heads/master.tar.gz") {} }:
let 
    mkData = name: data: {
        inherit name data;
    };
    minWallpaperIdx = 1;
    maxWallpaperIdx = 21;
in with pkgs; rec {
    apps = {
        la-quiz = {
            N-img = mkData "GLAA-N.png" ./data/apps/la-quiz/GLAA-N.png;
            E-img = mkData "GLAA-E.png" ./data/apps/la-quiz/GLAA-E.png;
            C-img = mkData "GLAA-C.png" ./data/apps/la-quiz/GLAA-C.png;
            S-img = mkData "GLAA-S.png" ./data/apps/la-quiz/GLAA-S.png;
        };
    };
    dashboards = {
        # Pinned upstream export of grafana.com dashboard #1860 ("Node Exporter
        # Full"), consumed by anixpkgs' metricsNode module. It lives here rather
        # than in anixpkgs because every host fetches the anixpkgs tarball on
        # every upgrade, and this single file is ~10% of that repo's content.
        node-exporter-full = mkData "node-exporter-full.json" ./data/dashboards/node-exporter-full.json;
        # Hand-authored dashboard for github.com/burk3/nix-exporter (which ships
        # none): Nix store, daemon, build and upkeep metrics. Queries Prometheus
        # by anixpkgs' pinned `anix-prometheus` uid.
        nix-exporter = mkData "nix-exporter.json" ./data/dashboards/nix-exporter.json;
    };
    web = {
        anix-theme = mkData "anix-theme.css" ./data/web/anix-theme.css;
        landing = mkData "landing.css" ./data/web/landing.css;
        page-controls = mkData "page-controls.css" ./data/web/page-controls.css;
    };
    # Assorted HTML pages listed by anixpkgs' Z-Pages UI. The whole directory is
    # one asset, so adding a page needs no change here (see its README.md).
    z-pages = mkData "z-pages" ./data/z-pages;
    fonts = {
        nexa = mkData "nexa.ttf" ./data/fonts/nexa.ttf;
    };
    img = {
        wallpapers = (builtins.listToAttrs (
            builtins.genList (i:
                let idx = i + minWallpaperIdx;
                in {
                    name = "wallpaper${toString idx}";
                    value = mkData "wallpaper.png" ./data/img/wallpaper${toString idx}.png;
                }
            ) (maxWallpaperIdx - minWallpaperIdx + 1)
        )) // { inherit minWallpaperIdx maxWallpaperIdx; };
        ajt-logo-white = mkData "ajt.png" ./data/img/ajt.png;
        ajt-logo-outline = mkData "ajt_outline.png" ./data/img/ajt_outline.png;
        anix-logo-bmp  = mkData "anixpkgs.png" ./data/img/anixpkgs.png;
        anix-logo-svg  = mkData "anixpkgs.svg" ./data/img/anixpkgs.svg;
        anix-logo-white-bmp  = mkData "anixpkgs.png" ./data/img/anixpkgs_white.png;
        anix-logo-white-svg  = mkData "anixpkgs.svg" ./data/img/anixpkgs_white.svg;
        blank-svg      = mkData "blank.svg" ./data/img/blank.svg;
    };
    models = {
        spleeter = {
            checkpoint  = mkData "checkpoint" ./data/models/2stems/checkpoint;
            model-data  = mkData "model.data-00000-of-00001" ./data/models/2stems/model.data-00000-of-00001;
            model-index = mkData "model.index" ./data/models/2stems/model.index;
            model-meta  = mkData "model.meta" ./data/models/2stems/model.meta;
        };
        gender = {
            proto   = mkData "proto.prototxt" ./data/models/gender/proto.prototxt;
            weights = mkData "weights.caffemodel" ./data/models/gender/weights.caffemodel;
        };
    };
    media = {
        # Regression fixtures for bit-rs checks. Each clip has a .json of
        # expected answers next to it, so the clip and what it should
        # produce always change together.
        bitd = {
            cozy-video-dolphins = mkData "cozy-video-dolphins.mp4" ./data/media/bitd/cozy-video-dolphins.mp4;
            cozy-video-dolphins-expect = mkData "cozy-video-dolphins.json" ./data/media/bitd/cozy-video-dolphins.json;
        };
    };
    records = {
        crypt = mkData "HOhuKN.tyz" ./data/records/HOhuKN.tyz;
        rcloneConf = mkData "rclone.conf.tyz" ./data/records/rclone.conf.tyz;
    };
    icons = {
        apps = {
            home-vpn = mkData "home-vpn.png" ./data/icons/apps/home-vpn.png;
            folio = mkData "folio.png" ./data/icons/apps/folio.png;
            nexus = mkData "nexus.png" ./data/icons/apps/nexus.png;
        };
        favicons = {
            arrows-rotate  = mkData "arrows-rotate.svg"  ./data/icons/favicons/arrows-rotate.svg;
            key            = mkData "key.svg"            ./data/icons/favicons/key.svg;
            piggy-bank     = mkData "piggy-bank.svg"     ./data/icons/favicons/piggy-bank.svg;
            inbox          = mkData "inbox.svg"          ./data/icons/favicons/inbox.svg;
            brain          = mkData "brain.svg"          ./data/icons/favicons/brain.svg;
            comment-dots   = mkData "comment-dots.svg"   ./data/icons/favicons/comment-dots.svg;
            map-location-dot = mkData "map-location-dot.svg" ./data/icons/favicons/map-location-dot.svg;
            gears          = mkData "gears.svg"          ./data/icons/favicons/gears.svg;
            list-check     = mkData "list-check.svg"     ./data/icons/favicons/list-check.svg;
            envelope       = mkData "envelope.svg"       ./data/icons/favicons/envelope.svg;
            graduation-cap = mkData "graduation-cap.svg" ./data/icons/favicons/graduation-cap.svg;
            download       = mkData "download.svg"       ./data/icons/favicons/download.svg;
            folder         = mkData "folder.svg"         ./data/icons/favicons/folder.svg;
            tv             = mkData "tv.svg"             ./data/icons/favicons/tv.svg;
            music          = mkData "music.svg"          ./data/icons/favicons/music.svg;
            gamepad        = mkData "gamepad.svg"        ./data/icons/favicons/gamepad.svg;
            ranking-star   = mkData "ranking-star.svg"   ./data/icons/favicons/ranking-star.svg;
            network-wired  = mkData "network-wired.svg"  ./data/icons/favicons/network-wired.svg;
            file-lines     = mkData "file-lines.svg"     ./data/icons/favicons/file-lines.svg;
        };
        fa6-solid = {
            arrows-rotate  = mkData "arrows-rotate.svg"  ./data/icons/fa6-solid/arrows-rotate.svg;
            key            = mkData "key.svg"            ./data/icons/fa6-solid/key.svg;
            piggy-bank     = mkData "piggy-bank.svg"     ./data/icons/fa6-solid/piggy-bank.svg;
            inbox          = mkData "inbox.svg"          ./data/icons/fa6-solid/inbox.svg;
            brain          = mkData "brain.svg"          ./data/icons/fa6-solid/brain.svg;
            comment-dots   = mkData "comment-dots.svg"   ./data/icons/fa6-solid/comment-dots.svg;
            map-location-dot = mkData "map-location-dot.svg" ./data/icons/fa6-solid/map-location-dot.svg;
            gears          = mkData "gears.svg"          ./data/icons/fa6-solid/gears.svg;
            list-check     = mkData "list-check.svg"     ./data/icons/fa6-solid/list-check.svg;
            envelope       = mkData "envelope.svg"       ./data/icons/fa6-solid/envelope.svg;
            graduation-cap = mkData "graduation-cap.svg" ./data/icons/fa6-solid/graduation-cap.svg;
            download       = mkData "download.svg"       ./data/icons/fa6-solid/download.svg;
            book-open      = mkData "book-open.svg"      ./data/icons/fa6-solid/book-open.svg;
            chart-line     = mkData "chart-line.svg"     ./data/icons/fa6-solid/chart-line.svg;
            rocket         = mkData "rocket.svg"         ./data/icons/fa6-solid/rocket.svg;
            film           = mkData "film.svg"           ./data/icons/fa6-solid/film.svg;
            clipboard-check = mkData "clipboard-check.svg" ./data/icons/fa6-solid/clipboard-check.svg;
            calendar-check = mkData "calendar-check.svg" ./data/icons/fa6-solid/calendar-check.svg;
            house          = mkData "house.svg"          ./data/icons/fa6-solid/house.svg;
            server         = mkData "server.svg"         ./data/icons/fa6-solid/server.svg;
            folder         = mkData "folder.svg"         ./data/icons/fa6-solid/folder.svg;
            tv             = mkData "tv.svg"             ./data/icons/fa6-solid/tv.svg;
            music          = mkData "music.svg"          ./data/icons/fa6-solid/music.svg;
            gamepad        = mkData "gamepad.svg"        ./data/icons/fa6-solid/gamepad.svg;
            ranking-star   = mkData "ranking-star.svg"   ./data/icons/fa6-solid/ranking-star.svg;
            network-wired  = mkData "network-wired.svg"  ./data/icons/fa6-solid/network-wired.svg;
            file-lines     = mkData "file-lines.svg"     ./data/icons/fa6-solid/file-lines.svg;
        };
    };
    themes = {
        nordic-gtk4 = {
            css = mkData "gtk.css" (callPackage ./data/themes/nordic-gtk4/css.nix { dark = false; });
            css-dark = mkData "gtk-dark.css" (callPackage ./data/themes/nordic-gtk4/css.nix { dark = true; });
            thumbnail = mkData "thumbnail.png" ./data/themes/nordic-gtk4/thumbnail.png;
        };
    };
}
