/**
 * Copyright 2018 Google Inc. All Rights Reserved.
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *     http://www.apache.org/licenses/LICENSE-2.0
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

// If the loader is already loaded, just stop.
if (!self.define) {
  let registry = {};

  // Used for `eval` and `importScripts` where we can't get script URL by other means.
  // In both cases, it's safe to use a global var because those functions are synchronous.
  let nextDefineUri;

  const singleRequire = (uri, parentUri) => {
    uri = new URL(uri + ".js", parentUri).href;
    return registry[uri] || (

        new Promise(resolve => {
          if ("document" in self) {
            const script = document.createElement("script");
            script.src = uri;
            script.onload = resolve;
            document.head.appendChild(script);
          } else {
            nextDefineUri = uri;
            importScripts(uri);
            resolve();
          }
        })

      .then(() => {
        let promise = registry[uri];
        if (!promise) {
          throw new Error(`Module ${uri} didn’t register its module`);
        }
        return promise;
      })
    );
  };

  self.define = (depsNames, factory) => {
    const uri = nextDefineUri || ("document" in self ? document.currentScript.src : "") || location.href;
    if (registry[uri]) {
      // Module is already loading or loaded.
      return;
    }
    let exports = {};
    const require = depUri => singleRequire(depUri, uri);
    const specialDeps = {
      module: { uri },
      exports,
      require
    };
    registry[uri] = Promise.all(depsNames.map(
      depName => specialDeps[depName] || require(depName)
    )).then(deps => {
      factory(...deps);
      return exports;
    });
  };
}
define(['./workbox-afac4cd2'], (function (workbox) { 'use strict';

  self.skipWaiting();
  workbox.clientsClaim();
  /**
   * The precacheAndRoute() method efficiently caches and responds to
   * requests for URLs in the manifest.
   * See https://goo.gl/S9QRab
   */
  workbox.precacheAndRoute([{
    "url": "registerSW.js",
    "revision": "402b66900e731ca748771b6fc5e7a068"
  }, {
    "url": "pwa-maskable-512x512.png",
    "revision": "924aa86956b61e55b58444919edeb608"
  }, {
    "url": "pwa-512x512.png",
    "revision": "5dfacb76bdd452813b0117146a30967f"
  }, {
    "url": "pwa-192x192.png",
    "revision": "f2971d4244134c96ef6c75f4a4a121c9"
  }, {
    "url": "assets/tex_brick_facade_1796678363207-DA8r6q_i.jpg",
    "revision": "15c264a90ee3e3f11b3d8112146dcc20"
  }, {
    "url": "index.html",
    "revision": "0a4fd1949313724f506b39767d8593ab"
  }, {
    "url": "icon.svg",
    "revision": "848d6efd102384e9ece166d12e7c7dd5"
  }, {
    "url": "favicon.ico",
    "revision": "9628bbaed1ddffd6ec4ea6230777f80b"
  }, {
    "url": "apple-touch-icon.png",
    "revision": "d70abf8f031f2dbc62a74d4d7357bd3c"
  }, {
    "url": "draco/draco_wasm_wrapper.js",
    "revision": "5900efaec20d6859eb66417fedb1acb4"
  }, {
    "url": "draco/draco_decoder.js",
    "revision": "69b56a1d86b226ea41399f572eccc9ce"
  }, {
    "url": "assets/world-map-data-Deg91p2Q.js",
    "revision": "0e50a97744ad9573638ae034d5db3535"
  }, {
    "url": "assets/three-extras-AHY7KpMl.js",
    "revision": null
  }, {
    "url": "assets/three-core-CtpHVYLo.js",
    "revision": null
  }, {
    "url": "assets/react-vendor-BcfKvM0J.js",
    "revision": null
  }, {
    "url": "assets/dress-cox-avatar.png",
    "revision": "16b18c526dc7df35563362e1a73c0aeb"
  }, {
    "url": "assets/kaptur-avatar.png",
    "revision": "e0ce548c3399546339d212ebb2e5e041"
  }, {
    "url": "assets/index-DoAJ5-YJ.js",
    "revision": null
  }, {
    "url": "assets/index-D-HHLWKM.css",
    "revision": null
  }, {
    "url": "assets/chelmek-layout-fix.css",
    "revision": "b2189518fdef5aef73d45aa43b7182ff"
  }, {
    "url": "assets/firebase-vendor-B6n8hXnX.js",
    "revision": null
  }, {
    "url": "assets/chelmekTextures-B8l1oqgq.js",
    "revision": null
  }, {
    "url": "assets/chelmekPowers-C4loVu4h.js",
    "revision": null
  }, {
    "url": "assets/chelmekEngine-BnsjoO4I.js",
    "revision": "2170d0ee7d4f87e5423ed133be95a6ad"
  }, {
    "url": "assets/chelmekData-2b_Bl3lZ.js",
    "revision": null
  }, {
    "url": "assets/ConnectorStudioModal-DR8YMPBu.js",
    "revision": null
  }, {
    "url": "assets/ChelmekHud-Bqs4keeK.js",
    "revision": null
  }, {
    "url": "assets/CharacterPreviewStage-BcuSh2Ck.js",
    "revision": null
  }, {
    "url": "assets/models/iron-man/textures/concrete.png",
    "revision": null
  }, {
    "url": "assets/models/iron-man/textures/M-COC_iOS_HERO_Tony_Stark_Iron_Man_Mark_VII_Body_S.png",
    "revision": null
  }, {
    "url": "assets/models/iron-man/textures/M-COC_iOS_HERO_Tony_Stark_Iron_Man_Mark_VII_Body_N.png",
    "revision": null
  }, {
    "url": "assets/models/iron-man/textures/M-COC_iOS_HERO_Tony_Stark_Iron_Man_Mark_VII_Body_E.png",
    "revision": null
  }, {
    "url": "assets/models/iron-man/textures/M-COC_iOS_HERO_Tony_Stark_Iron_Man_Mark_VII_Body_D.png",
    "revision": null
  }, {
    "url": "assets/aistudio/chelmek_szpont_app_icon_512_f3037ab8.png",
    "revision": null
  }, {
    "url": "apple-touch-icon.png",
    "revision": "d70abf8f031f2dbc62a74d4d7357bd3c"
  }, {
    "url": "favicon.ico",
    "revision": "9628bbaed1ddffd6ec4ea6230777f80b"
  }, {
    "url": "pwa-192x192.png",
    "revision": "f2971d4244134c96ef6c75f4a4a121c9"
  }, {
    "url": "pwa-512x512.png",
    "revision": "5dfacb76bdd452813b0117146a30967f"
  }, {
    "url": "pwa-maskable-512x512.png",
    "revision": "924aa86956b61e55b58444919edeb608"
  }, {
    "url": "manifest.webmanifest",
    "revision": "6c6f330984fe6a0111910729fa7d421f"
  }], {});
  workbox.cleanupOutdatedCaches();
  workbox.registerRoute(new workbox.NavigationRoute(workbox.createHandlerBoundToURL("index.html")));
  workbox.registerRoute(/\/assets\/.*\.(?:glb|fbx|jpg|jpeg|png|webp|json)$/i, new workbox.CacheFirst({
    "cacheName": "chelmek-3d-assets-cache",
    plugins: [new workbox.ExpirationPlugin({
      maxEntries: 64,
      maxAgeSeconds: 2592000
    }), new workbox.CacheableResponsePlugin({
      statuses: [0, 200]
    })]
  }), 'GET');
  workbox.registerRoute(/^https:\/\/fonts\.googleapis\.com\/.*/i, new workbox.CacheFirst({
    "cacheName": "google-fonts-cache",
    plugins: [new workbox.ExpirationPlugin({
      maxEntries: 10,
      maxAgeSeconds: 31536000
    }), new workbox.CacheableResponsePlugin({
      statuses: [0, 200]
    })]
  }), 'GET');
  workbox.registerRoute(/^https:\/\/fonts\.gstatic\.com\/.*/i, new workbox.CacheFirst({
    "cacheName": "gstatic-fonts-cache",
    plugins: [new workbox.ExpirationPlugin({
      maxEntries: 10,
      maxAgeSeconds: 31536000
    }), new workbox.CacheableResponsePlugin({
      statuses: [0, 200]
    })]
  }), 'GET');

}));
