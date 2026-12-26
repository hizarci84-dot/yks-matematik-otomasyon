import os
import sys
import json
import time
import random
import requests
import subprocess
import traceback
from datetime import datetime, timedelta, timezone

# Configure UTF-8 for console output on Windows
try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass

try:
    from dotenv import load_dotenv
    env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env"))
    load_dotenv(dotenv_path=env_path)
except Exception:
    pass

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from engine.multi_slide_generator import MultiSlideStoryGenerator
from engine.maarif_carousel_generator import MaarifCarouselGenerator
from engine.maarif_video_generator import MaarifVideoGenerator
from engine.video_generator import ReelsVideoGenerator

class InstagramPublisher:
    def __init__(
        self,
        state_file="data/state.json",
        campaign_file="data/campaign_97_days.json",
        short_video_state_file="data/short_video_state.json",
        maarif_state_file="data/maarif_state.json",
        maarif_curriculum_file="data/maarif_curriculum.json",
    ):
        self.state_file = state_file
        self.campaign_file = campaign_file
        self.short_video_state_file = short_video_state_file
        self.maarif_state_file = maarif_state_file
        self.maarif_curriculum_file = maarif_curriculum_file
        
        # Meta Graph API (Official - Safe, permanent, 0% ban risk)
        self.account_id = os.environ.get("INSTAGRAM_ACCOUNT_ID", "").strip()
        self.access_token = os.environ.get("INSTAGRAM_ACCESS_TOKEN", "").strip()
        
        self.github_repo = os.environ.get("GITHUB_REPOSITORY", "hizarci84-dot/yks-matematik-otomasyon")
        self.github_ref = os.environ.get("GITHUB_REF_NAME", "main")
        
        self.multi_slide_gen = MultiSlideStoryGenerator()
        self.maarif_carousel_gen = MaarifCarouselGenerator()
        self.maarif_video_gen = MaarifVideoGenerator()
        self.video_gen = ReelsVideoGenerator()

    def load_state(self):
        if not os.path.exists(self.state_file):
            return {"current_day": 1, "published_history": []}
        with open(self.state_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def save_state(self, state):
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)

    def load_short_video_state(self):
        if not os.path.exists(self.short_video_state_file):
            return {"last_published_date": None, "published_history": [], "queue": []}
        with open(self.short_video_state_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def save_short_video_state(self, state):
        with open(self.short_video_state_file, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)

    def load_day_data(self, day_num):
        with open(self.campaign_file, "r", encoding="utf-8") as f:
            days = json.load(f)
        day_data = next((d for d in days if d["day"] == day_num), None)
        return day_data

    def push_assets_to_github(self):
        """Pushes rendered slides to GitHub repository so they are instantly accessible via raw.githubusercontent.com."""
        try:
            print("🚀 Committing and pushing rendered slides to GitHub CDN...")
            subprocess.run(["git", "config", "--global", "user.name", "Müfit Hoca Bot"], check=False)
            subprocess.run(["git", "config", "--global", "user.email", "bot@mufithocailematematik.com"], check=False)
            subprocess.run(["git", "add", "dist/"], check=False)
            subprocess.run(["git", "commit", "-m", "chore: upload rendered story assets [skip ci]"], check=False)
            res = subprocess.run(["git", "push", "origin", self.github_ref], check=False, capture_output=True, text=True)
            print(f"Git push result: {res.stdout.strip()} {res.stderr.strip()}")
            time.sleep(3) # Wait for GitHub CDN propagation
        except Exception as e:
            print(f"Git push note: {e}")

    def _require_credentials(self):
        if not self.account_id or not self.access_token:
            raise Exception(
                "❌ HATA: INSTAGRAM_ACCOUNT_ID veya INSTAGRAM_ACCESS_TOKEN bulunamadı!\n"
                "Lütfen GitHub Repo -> Settings -> Secrets and variables -> Actions menüsünden "
                "INSTAGRAM_ACCOUNT_ID ve INSTAGRAM_ACCESS_TOKEN anahtarlarını ekleyin."
            )

    @staticmethod
    def _is_transient_meta_error(err_obj):
        return isinstance(err_obj, dict) and (
            bool(err_obj.get("is_transient")) or err_obj.get("code") in (1, 2)
        )

    def _post_meta_with_retry(self, url, data, action_label, timeout=30, max_attempts=3, retry_delay=6):
        last_err = None
        for attempt in range(1, max_attempts + 1):
            try:
                res = requests.post(url, data={**data, "access_token": self.access_token}, timeout=timeout)
                try:
                    res_data = res.json()
                except ValueError:
                    res_data = {}

                if "error" in res_data:
                    err_obj = res_data["error"]
                    last_err = Exception(f"{action_label}: {err_obj}")
                    if attempt < max_attempts and self._is_transient_meta_error(err_obj):
                        wait_s = retry_delay * attempt
                        print(f"  ⚠️ Geçici Meta API hatası ({err_obj.get('code')}): {wait_s}s sonra yeniden denenecek ({attempt}/{max_attempts})...")
                        time.sleep(wait_s)
                        continue
                    raise last_err

                if res.status_code >= 500:
                    last_err = Exception(f"{action_label}: HTTP {res.status_code} {res.text[:200]}")
                    if attempt < max_attempts:
                        wait_s = retry_delay * attempt
                        print(f"  ⚠️ Meta HTTP {res.status_code}; {wait_s}s sonra yeniden denenecek ({attempt}/{max_attempts})...")
                        time.sleep(wait_s)
                        continue
                    raise last_err

                return res_data
            except requests.RequestException as exc:
                last_err = exc
                if attempt < max_attempts:
                    wait_s = retry_delay * attempt
                    print(f"  ⚠️ Ağ hatası ({exc}); {wait_s}s sonra yeniden denenecek ({attempt}/{max_attempts})...")
                    time.sleep(wait_s)
                    continue
                raise
        raise last_err

    def _create_media_container(self, payload, timeout=30):
        create_url = f"https://graph.facebook.com/v20.0/{self.account_id}/media"
        res_data = self._post_meta_with_retry(
            create_url,
            payload,
            action_label="Meta Graph API Create Container Error",
            timeout=timeout,
        )
        return res_data["id"]

    def _wait_for_container_ready(self, creation_id, label="Media", max_polls=24, poll_interval=5):
        status_url = f"https://graph.facebook.com/v20.0/{creation_id}"
        for p in range(max_polls):
            time.sleep(poll_interval)
            status_res = requests.get(
                status_url,
                params={"fields": "status_code,status", "access_token": self.access_token},
                timeout=20,
            )
            status_data = status_res.json()
            status_code = status_data.get("status_code", "")
            print(f"     [{label}] Status check {p+1}/{max_polls}: {status_code}")
            if status_code == "FINISHED":
                return True
            if status_code == "ERROR":
                raise Exception(f"{label} container error on Meta servers: {status_data}")
        raise Exception(f"{label} container timed out waiting for FINISHED (id={creation_id})")

    def _publish_media_container(self, creation_id, timeout=30):
        pub_url = f"https://graph.facebook.com/v20.0/{self.account_id}/media_publish"
        pub_data = self._post_meta_with_retry(
            pub_url,
            {"creation_id": creation_id},
            action_label="Meta Graph API Publish Error",
            timeout=timeout,
        )
        return pub_data["id"]

    def _upload_to_catbox(self, file_path):
        """Upload local media file to Catbox and return direct HTTPS URL (or None)."""
        try:
            with open(file_path, "rb") as f:
                res = requests.post(
                    "https://catbox.moe/user/api.php",
                    data={"reqtype": "fileupload"},
                    files={"fileToUpload": f},
                    timeout=90,
                )
            if res.status_code == 200 and res.text.startswith("https://"):
                url = res.text.strip()
                print(f"  -> Fallback Catbox URL: {url}")
                return url
        except Exception as e:
            print(f"  -> Catbox fallback note: {e}")
        return None

    def upload_to_public_url(self, file_path):
        """Returns direct GitHub Raw URL or fallback uploader."""
        rel_path = os.path.relpath(file_path, start=os.getcwd()).replace("\\", "/")
        github_raw = f"https://raw.githubusercontent.com/{self.github_repo}/{self.github_ref}/{rel_path}"

        # Verify if GitHub Raw is accessible without downloading the full asset
        try:
            r = requests.head(github_raw, timeout=10, allow_redirects=True)
            if r.status_code == 200:
                print(f"  -> GitHub CDN Raw URL verified: {github_raw}")
                return github_raw
        except Exception:
            pass

        catbox_url = self._upload_to_catbox(file_path)
        if catbox_url:
            return catbox_url

        return github_raw

    def _publish_video_story_from_url(self, video_url):
        creation_id = self._create_media_container(
            {"video_url": video_url, "media_type": "STORIES"},
            timeout=30,
        )
        print(f"  -> Story video container created: {creation_id}. Waiting for Meta processing...")
        self._wait_for_container_ready(creation_id, label="Story Video", max_polls=24, poll_interval=5)
        story_media_id = self._publish_media_container(creation_id, timeout=30)
        return story_media_id

    def publish_video_story(self, video_path, use_github_cdn=False):
        """Publish a single 9:16 (<60s) MP4 video to Instagram Stories via Meta Graph API."""
        self._require_credentials()
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video file not found: {video_path}")

        print("\n==================================================")
        print("🎬 PUBLISHING VIDEO STORY VIA META GRAPH API")
        print(f"Target Account ID: {self.account_id}")
        print(f"Video: {video_path}")
        print("==================================================")

        if use_github_cdn:
            self.push_assets_to_github()

        video_url = self.upload_to_public_url(video_path)
        try:
            story_media_id = self._publish_video_story_from_url(video_url)
        except Exception as first_err:
            # If Meta failed to ingest the GitHub Raw URL, mirror the file to Catbox and retry.
            if "catbox.moe" in video_url:
                raise
            print(f"  ⚠️ İlk URL ile Story yayınlanamadı ({first_err}); Catbox aynası ile yeniden deneniyor...")
            catbox_url = self._upload_to_catbox(video_path)
            if not catbox_url:
                raise
            video_url = catbox_url
            story_media_id = self._publish_video_story_from_url(video_url)

        print(f"  ✅ SUCCESS: Video Story is live! (Media ID: {story_media_id})")

        return {
            "status": "success",
            "method": "official_meta_graph_api",
            "story_ids": [story_media_id],
            "video_url": video_url,
            "reels_id": None,
        }

    def publish_via_meta_graph_api(self, slide_paths, day_data=None, video_path=None, caption=""):
        """Official 100% safe Meta Graph API publishing for Stories and Reels."""
        print("\n==================================================")
        print("🚀 PUBLISHING VIA OFFICIAL META INSTAGRAM GRAPH API")
        print(f"Target Account ID: {self.account_id}")
        print("==================================================")

        # Ensure assets are on GitHub CDN first
        self.push_assets_to_github()

        published_story_ids = []

        # 1. Publish Story Slides in Sequence
        for i, slide_path in enumerate(slide_paths, start=1):
            print(f"\n[Story Slide {i}/{len(slide_paths)}] Processing {slide_path}...")
            image_url = self.upload_to_public_url(slide_path)

            creation_id = self._create_media_container(
                {"image_url": image_url, "media_type": "STORIES"},
                timeout=20,
            )
            print(f"  -> Story container created: {creation_id}")

            time.sleep(3) # Short buffer before publishing container

            story_media_id = self._publish_media_container(creation_id, timeout=20)
            print(f"  ✅ SUCCESS: Slide {i} is live on Instagram Stories! (Media ID: {story_media_id})")
            published_story_ids.append(story_media_id)

            if i < len(slide_paths):
                time.sleep(4)

        # 2. Publish Reels Video (if requested)
        reels_media_id = None
        if video_path and os.path.exists(video_path):
            print(f"\n[Reels Video] Processing {video_path}...")
            video_url = self.upload_to_public_url(video_path)
            try:
                creation_id = self._create_media_container(
                    {
                        "video_url": video_url,
                        "media_type": "REELS",
                        "caption": caption,
                        "share_to_feed": True,
                    },
                    timeout=30,
                )
                print(f"  -> Reels container created: {creation_id}. Waiting for processing...")
                self._wait_for_container_ready(creation_id, label="Reels", max_polls=15, poll_interval=6)
                reels_media_id = self._publish_media_container(creation_id, timeout=30)
                print(f"  ✅ SUCCESS: Reels Video is live! (Media ID: {reels_media_id})")
            except Exception as e:
                print(f"❌ Reels publish error: {e}")

        return {
            "status": "success",
            "method": "official_meta_graph_api",
            "story_ids": published_story_ids,
            "reels_id": reels_media_id
        }

    def build_reels_caption(self, day_data):
        day_num = day_data["day"]
        title = day_data["title"]
        hook = day_data.get("hook", "")
        history = day_data.get("history", "")
        tyt_links = ", ".join(day_data.get("tyt_ayt_links", []))
        surprising_fact = day_data.get("surprising_fact", "")
        quiz = day_data.get("quiz", {})
        quiz_q = quiz.get("question", "")
        quiz_opts = " | ".join([f"[{lbl}] {opt}" for lbl, opt in zip(["A", "B", "C", "D"], quiz.get("options", []))])

        caption = (
            f"📐 YKS & TYT-AYT ZİHİN HARİTASI • GÜN {day_num} / 97\n"
            f"📌 Konu: {title}\n\n"
            f"❓ \"{hook}\"\n\n"
            f"📜 Neden Doğdu? (Mantığı):\n{history}\n\n"
            f"🎯 Sınav Yansıması:\nBu kavram TYT/AYT'de {tyt_links} ünitelerinin temelidir.\n\n"
            f"💡 Şaşırtıcı Bilgi:\n{surprising_fact}\n\n"
            f"✍️ GÜNÜN SORUSU:\n{quiz_q}\n{quiz_opts}\n"
            f"👉 Doğru cevabınızı yorumlara yazın!\n\n"
            f"──────────────────\n"
            f"👨‍🏫 Hazırlayan: @mufithocailematematik\n"
            f"🏛️ Kaynak: @riyazihane (Matematik Deneyim Merkezi)\n"
            f"\"Matematik sadece formül değil; insanlığın düşünme tarihidir.\"\n\n"
            f"#yks #yks2026 #tyt #ayt #tytmatematik #aytmatematik #matematik "
            f"#zihinharitası #ykskampı #mufithocailematematik #riyazihane"
        )
        return caption

    TR_TZ = timezone(timedelta(hours=3))

    @classmethod
    def _extract_short_publish_date_tr(cls, sv_state):
        """Resolve last short video publish calendar date in Turkey time (UTC+3)."""
        explicit = sv_state.get("last_published_date_tr")
        if explicit:
            return str(explicit).strip()[:10]

        raw = str(sv_state.get("last_published_date") or "").strip()
        if not raw:
            return None
        if "TSİ" in raw:
            return raw[:10]

        try:
            dt_utc = datetime.strptime(raw[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
            return dt_utc.astimezone(cls.TR_TZ).strftime("%Y-%m-%d")
        except ValueError:
            return raw[:10]

    @classmethod
    def merge_short_video_states(cls, remote_state, local_state):
        """Conflict-free merge of remote queue additions with locally published Story state."""
        remote_hist = list(remote_state.get("published_history") or [])
        local_hist = list(local_state.get("published_history") or [])

        merged_hist = []
        seen_keys = set()
        for entry in remote_hist + local_hist:
            key = entry.get("sha256") or entry.get("slug")
            if key and key in seen_keys:
                continue
            if key:
                seen_keys.add(key)
            merged_hist.append(entry)

        merged_queue = []
        queued_keys = set()
        for item in list(remote_state.get("queue") or []) + list(local_state.get("queue") or []):
            key = item.get("sha256") or item.get("slug")
            if key and (key in seen_keys or key in queued_keys):
                continue
            if key:
                queued_keys.add(key)
            merged_queue.append(item)

        remote_date = cls._extract_short_publish_date_tr(remote_state) or ""
        local_date = cls._extract_short_publish_date_tr(local_state) or ""
        if local_date >= remote_date:
            latest_date_tr = local_date or None
            latest_ts = local_state.get("last_published_date") or remote_state.get("last_published_date")
        else:
            latest_date_tr = remote_date or None
            latest_ts = remote_state.get("last_published_date") or local_state.get("last_published_date")

        return {
            "last_published_date": latest_ts,
            "last_published_date_tr": latest_date_tr,
            "published_history": merged_hist,
            "queue": merged_queue,
        }

    def run_next_short_video(self, use_github_cdn=False, force=False):
        """Publish the next queued <60s short video story (at most once per TSİ day unless forced)."""
        sv_state = self.load_short_video_state()
        now_tr = datetime.now(self.TR_TZ)
        today_tr = now_tr.strftime("%Y-%m-%d")
        last_date_tr = self._extract_short_publish_date_tr(sv_state)

        if not force and last_date_tr == today_tr:
            print(f"ℹ️ Short video story already published today ({today_tr} TSİ). Skipping duplicate run.")
            return False

        queue = sv_state.get("queue", [])
        if not queue:
            print("Short video queue completed! No remaining videos in queue.")
            return False

        next_item = queue[0]
        video_path = next_item["video_path"]
        title = next_item.get("title", os.path.basename(video_path))
        print(f"==================================================")
        print(f"STARTING SHORT VIDEO STORY QUEUE: {title}")
        print(f"Remaining in queue (including this): {len(queue)}")
        print(f"Time (TSİ): {now_tr.strftime('%Y-%m-%d %H:%M:%S TSİ')}")
        print(f"==================================================")

        publish_result = self.publish_video_story(video_path, use_github_cdn=use_github_cdn)

        now_tr_str = now_tr.strftime("%Y-%m-%d %H:%M:%S TSİ")
        history_entry = {
            "slug": next_item.get("slug"),
            "title": title,
            "source_file": next_item.get("source_file"),
            "sha256": next_item.get("sha256"),
            "video_path": video_path,
            "published_at": now_tr_str,
            "published_date_tr": today_tr,
            "result": publish_result,
        }
        sv_state.setdefault("published_history", []).append(history_entry)
        sv_state["queue"] = queue[1:]
        sv_state["last_published_date"] = now_tr_str
        sv_state["last_published_date_tr"] = today_tr
        self.save_short_video_state(sv_state)

        print(f"\n✨ SUCCESS: '{title}' published to Stories! Remaining in queue: {len(sv_state['queue'])}.")
        return True

    def run_daily_publish(self, publish_video=False, force_short=False):
        state = self.load_state()
        curr_day = state.get("current_day", 1)
        total_days = state.get("total_days", 97)
        
        if curr_day > total_days:
            print(f"97-day slide campaign completed (day {curr_day} > {total_days}). Checking short video queue...")
            self.run_next_short_video(use_github_cdn=False, force=force_short)
            return

        print(f"==================================================")
        print(f"STARTING DAILY PUBLISH PIPELINE: DAY {curr_day} / {total_days}")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"==================================================")

        day_data = self.load_day_data(curr_day)
        if not day_data:
            print(f"Error: Day {curr_day} data not found in campaign JSON!")
            return

        # 1. Render 3-Slide Story Suite
        slide_paths = self.multi_slide_gen.generate_day_suite(day_data)
        
        # 2. Optionally Render Reels Video
        video_path = None
        if publish_video:
            video_path = self.video_gen.generate_video(day_data, filename=f"reels_day_{curr_day:03d}.mp4")

        # 3. Build Rich Caption
        caption = self.build_reels_caption(day_data)

        # 4. Publish to Instagram (Meta Official Graph API)
        self._require_credentials()

        publish_result = self.publish_via_meta_graph_api(
            slide_paths, day_data=day_data, video_path=video_path, caption=caption
        )

        # 5. Update State
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        history_entry = {
            "day": curr_day,
            "title": day_data["title"],
            "published_at": now_str,
            "result": publish_result
        }
        
        state["published_history"].append(history_entry)
        state["last_published_date"] = now_str
        state["current_day"] = curr_day + 1
        self.save_state(state)

        print(f"\n✨ SUCCESS: Day {curr_day} finished cleanly. Next run will be Day {curr_day + 1}.")

    # =========================================================================
    # MAARİF MODELİ 9-12. SINIF GÜNLÜK FEED CAROUSEL PIPELINE
    # =========================================================================
    def _load_json_file(self, path, default):
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return default

    def _save_json_file(self, path, data):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _push_maarif_assets(self, slide_paths):
        """Commits and pushes Maarif carousel images so GitHub Raw CDN serves HTTPS 200 to Meta."""
        try:
            print("🚀 Staging & pushing Maarif carousel slides to GitHub CDN...")
            subprocess.run(["git", "add", "--"] + list(slide_paths), check=False)
            diff_check = subprocess.run(["git", "diff", "--cached", "--quiet"], check=False)
            if diff_check.returncode == 0:
                print("  -> Assets already up to date in git index.")
            else:
                subprocess.run(
                    [
                        "git",
                        "-c",
                        "user.name=Müfit Hoca Bot",
                        "-c",
                        "user.email=bot@mufithocailematematik.com",
                        "commit",
                        "-m",
                        "chore: publish daily maarif carousel assets [skip ci]",
                    ],
                    check=False,
                )
            push_res = subprocess.run(
                ["git", "push", "origin", self.github_ref],
                check=False,
                capture_output=True,
                text=True,
            )
            if push_res.returncode != 0:
                print(f"  -> Initial push deferred ({push_res.stderr.strip()}); rebasing...")
                subprocess.run(
                    ["git", "pull", "--rebase", "--autostash", "origin", self.github_ref],
                    check=False,
                )
                push_res = subprocess.run(
                    ["git", "push", "origin", self.github_ref],
                    check=False,
                    capture_output=True,
                    text=True,
                )
            print(f"  -> Git push exit={push_res.returncode} {push_res.stdout.strip()} {push_res.stderr.strip()}")
            time.sleep(3)
        except Exception as exc:
            print(f"  -> Git push note: {exc}")

    DEFAULT_ANTALYA_LOCATION_ID = "114957048520360"

    def _resolve_location_id(self, location_query="Antalya", explicit_id=None):
        """Resolves Meta Facebook Place Page ID (location_id) with Antalya fallback."""
        if explicit_id:
            return str(explicit_id).strip()

        env_loc = os.environ.get("INSTAGRAM_LOCATION_ID", "").strip()
        if env_loc:
            return env_loc

        if not location_query:
            return None

        query_clean = location_query.strip()
        try:
            res = requests.get(
                "https://graph.facebook.com/v20.0/pages/search",
                params={
                    "q": query_clean,
                    "fields": "id,name,location",
                    "limit": 5,
                    "access_token": self.access_token,
                },
                timeout=15,
            )
            data = res.json() if res.ok else {}
            for place in data.get("data", []):
                loc = place.get("location") or {}
                if place.get("id") and ("latitude" in loc or "longitude" in loc):
                    print(f"  -> Resolved Meta location '{place.get('name')}': {place['id']}")
                    return str(place["id"])
        except Exception as exc:
            print(f"  -> Meta pages/search skipped ({exc})")

        if query_clean.lower() == "antalya":
            print(f"  -> Using verified Antalya default location_id: {self.DEFAULT_ANTALYA_LOCATION_ID}")
            return self.DEFAULT_ANTALYA_LOCATION_ID
        return None

    def publish_carousel_post(self, image_paths, caption, location_query="Antalya", location_id=None, use_github_cdn=True):
        """Publishes a multi-slide image carousel (with caption + location_id) to Instagram Feed."""
        self._require_credentials()
        if len(image_paths) < 2 or len(image_paths) > 10:
            raise ValueError(f"Carousel requires 2..10 images, got {len(image_paths)}")
        for path in image_paths:
            if not os.path.exists(path):
                raise FileNotFoundError(f"Carousel slide image not found: {path}")

        print("\n==================================================")
        print("🎠 PUBLISHING FEED CAROUSEL VIA META GRAPH API")
        print(f"Target Account ID: {self.account_id}")
        print(f"Slides: {len(image_paths)} | Location: {location_query or location_id or 'None'}")
        print("==================================================")

        if use_github_cdn:
            self._push_maarif_assets(image_paths)

        resolved_location_id = self._resolve_location_id(location_query=location_query, explicit_id=location_id)

        child_ids = []
        image_urls = []
        for idx, img_path in enumerate(image_paths, start=1):
            print(f"\n[Carousel Child {idx}/{len(image_paths)}] Resolving public URL for {img_path}...")
            public_url = self.upload_to_public_url(img_path)
            image_urls.append(public_url)
            child_id = self._create_media_container(
                {"image_url": public_url, "is_carousel_item": "true"},
                timeout=30,
            )
            print(f"  -> Child container created: {child_id}")
            self._wait_for_container_ready(child_id, label=f"Carousel Item {idx}", max_polls=12, poll_interval=2)
            child_ids.append(child_id)

        print(f"\n[Carousel Parent] Assembling {len(child_ids)} children...")
        parent_payload = {
            "media_type": "CAROUSEL",
            "children": ",".join(child_ids),
            "caption": caption,
        }
        applied_location_id = resolved_location_id
        if resolved_location_id:
            parent_payload["location_id"] = resolved_location_id

        try:
            carousel_container_id = self._create_media_container(parent_payload, timeout=30)
        except Exception as loc_err:
            if "location_id" in parent_payload:
                print(f"  ⚠️ Meta location_id ({applied_location_id}) rejected ({loc_err}); retrying without location tag...")
                parent_payload.pop("location_id", None)
                applied_location_id = None
                carousel_container_id = self._create_media_container(parent_payload, timeout=30)
            else:
                raise
        print(f"  -> Parent carousel container created: {carousel_container_id}. Waiting for Meta...")
        self._wait_for_container_ready(carousel_container_id, label="Feed Carousel", max_polls=20, poll_interval=3)

        published_id = self._publish_media_container(carousel_container_id, timeout=30)
        print(f"  ✅ SUCCESS: Feed Carousel is live on Instagram! (Media ID: {published_id})")

        return {
            "status": "success",
            "method": "official_meta_graph_api_carousel",
            "post_id": published_id,
            "carousel_container_id": carousel_container_id,
            "location_id": applied_location_id,
            "child_ids": child_ids,
            "image_urls": image_urls,
        }

    def _create_and_publish_feed_reel_from_url(self, video_url, caption, thumb_offset=None, location_id=None):
        payload = {
            "video_url": video_url,
            "media_type": "REELS",
            "caption": caption,
            "share_to_feed": True,
        }
        if thumb_offset is not None and int(thumb_offset) > 0:
            payload["thumb_offset"] = int(thumb_offset)
        applied_location_id = location_id
        if location_id:
            payload["location_id"] = location_id

        try:
            container_id = self._create_media_container(payload, timeout=30)
        except Exception as loc_err:
            if "location_id" in payload:
                print(f"  ⚠️ Meta location_id ({applied_location_id}) rejected on REELS ({loc_err}); retrying without location tag...")
                payload.pop("location_id", None)
                applied_location_id = None
                container_id = self._create_media_container(payload, timeout=30)
            else:
                raise

        print(f"  -> Feed Video container created: {container_id}. Waiting for Meta processing...")
        self._wait_for_container_ready(container_id, label="Maarif Feed Video", max_polls=24, poll_interval=5)
        published_id = self._publish_media_container(container_id, timeout=30)
        return published_id, container_id, applied_location_id

    def publish_reel_feed_post(
        self,
        video_path,
        caption,
        location_query="Antalya",
        location_id=None,
        thumb_offset=None,
        use_github_cdn=True,
    ):
        """Publishes a 1080x1350 (4:5) MP4 video to Instagram Feed (via REELS + share_to_feed=true)."""
        self._require_credentials()
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Feed video not found: {video_path}")

        print("\n==================================================")
        print("🎬 PUBLISHING 4:5 FEED VIDEO VIA META GRAPH API")
        print(f"Target Account ID: {self.account_id}")
        print(f"Video: {video_path} | Location: {location_query or location_id or 'None'}")
        print("==================================================")

        if use_github_cdn:
            self._push_maarif_assets([video_path])

        resolved_location_id = self._resolve_location_id(location_query=location_query, explicit_id=location_id)
        video_url = self.upload_to_public_url(video_path)
        try:
            published_id, container_id, applied_loc = self._create_and_publish_feed_reel_from_url(
                video_url,
                caption=caption,
                thumb_offset=thumb_offset,
                location_id=resolved_location_id,
            )
        except Exception as first_err:
            if "catbox.moe" in video_url:
                raise
            print(f"  ⚠️ İlk URL ile Feed Video yayınlanamadı ({first_err}); Catbox aynası ile yeniden deneniyor...")
            catbox_url = self._upload_to_catbox(video_path)
            if not catbox_url:
                raise
            video_url = catbox_url
            published_id, container_id, applied_loc = self._create_and_publish_feed_reel_from_url(
                video_url,
                caption=caption,
                thumb_offset=thumb_offset,
                location_id=resolved_location_id,
            )

        print(f"  ✅ SUCCESS: Feed Video is live on Instagram! (Media ID: {published_id})")
        return {
            "status": "success",
            "method": "official_meta_graph_api_feed_video",
            "post_id": published_id,
            "container_id": container_id,
            "location_id": applied_loc,
            "video_url": video_url,
        }

    def run_daily_maarif_post(
        self,
        post_num=None,
        dry_run=False,
        force=False,
        location_query="Antalya",
        location_id=None,
        use_github_cdn=True,
        aspect="9x16",
    ):
        """Generates & publishes next 9-12 Maarif Modeli Mathematics animated Video (9:16 Reels or 4:5 Feed)."""
        curriculum = self._load_json_file(self.maarif_curriculum_file, [])
        if not curriculum:
            raise Exception(f"Maarif curriculum catalog not found or empty: {self.maarif_curriculum_file}")

        state = self._load_json_file(
            self.maarif_state_file,
            {"current_index": 0, "total_posts": len(curriculum), "last_published_date": None, "published_posts": []},
        )

        tr_tz = timezone(timedelta(hours=3))
        now_tr = datetime.now(tr_tz)
        today_tr = now_tr.strftime("%Y-%m-%d")

        if not dry_run and not force and state.get("last_published_date") == today_tr:
            print(f"ℹ️ Maarif Feed post already published today ({today_tr} TSİ). Skipping duplicate run.")
            return None

        total = len(curriculum)
        curr_idx = state.get("current_index", 0)
        if post_num is not None:
            post = next((p for p in curriculum if p["post_num"] == post_num), None)
            if not post:
                raise ValueError(f"Post #{post_num} not found in {self.maarif_curriculum_file}")
            slot_idx = curriculum.index(post)
        else:
            slot_idx = curr_idx % total
            post = curriculum[slot_idx]

        print("==================================================")
        print(f"MAARİF GÜNLÜK VİDEO: POST #{post['post_num']} ({post['grade_label']} - {post['topic']})")
        print(f"Theme: {post['theme']} | Outcome: {post['outcome_code']}")
        print(f"Time (TSİ): {now_tr.strftime('%Y-%m-%d %H:%M:%S')}")
        print("==================================================")

        video_info = self.maarif_video_gen.generate_video(post, aspect=aspect)
        caption = MaarifVideoGenerator.build_caption(post)

        # Hard safety guard against accidental unwanted brand strings
        if "riyazihane" in caption.lower():
            raise ValueError("Forbidden brand term detected in Maarif caption!")

        if dry_run:
            print("\n🧪 DRY-RUN MODE: Skipping Meta Graph API publish & state mutation.")
            print(f"Location target: {location_query or location_id or 'None'} (default ID: {self.DEFAULT_ANTALYA_LOCATION_ID})")
            print(
                f"Generated Video: {video_info['video_path']} "
                f"({video_info.get('aspect', aspect)} {video_info.get('resolution', '')}, "
                f"{video_info['duration_sec']}s, {video_info['size_mb']} MB, thumb={video_info['thumb_offset_ms']}ms)"
            )
            print("\nCaption Preview:\n" + caption)
            return {
                "status": "dry_run",
                "post_num": post["post_num"],
                "video_info": video_info,
                "caption": caption,
                "location_query": location_query,
            }

        result = self.publish_reel_feed_post(
            video_info["video_path"],
            caption=caption,
            location_query=location_query,
            location_id=location_id,
            thumb_offset=video_info.get("thumb_offset_ms"),
            use_github_cdn=use_github_cdn,
        )

        state.setdefault("published_posts", []).append(
            {
                "post_num": post["post_num"],
                "id": post["id"],
                "grade": post["grade"],
                "topic": post["topic"],
                "format": f"video_{video_info.get('aspect', aspect)}",
                "resolution": video_info.get("resolution"),
                "duration_sec": video_info["duration_sec"],
                "location": location_query or "Antalya",
                "location_id": result.get("location_id"),
                "published_at": now_tr.strftime("%Y-%m-%d %H:%M:%S TSİ"),
                "post_id": result["post_id"],
            }
        )
        state["last_published_date"] = today_tr
        state["total_posts"] = total
        if post_num is None:
            state["current_index"] = curr_idx + 1
        self._save_json_file(self.maarif_state_file, state)

        next_post = curriculum[state["current_index"] % total]
        print(f"\n✨ SUCCESS: Published Post #{post['post_num']} ({post['grade_label']}). Next scheduled: Post #{next_post['post_num']} ({next_post['grade_label']} - {next_post['topic']}).")
        return result

    def fetch_reels_insights(self, limit=50):
        """Fetch 28-day account growth funnel + Reels engagement, retention, skip-rate & save/share KPIs."""
        import concurrent.futures

        self._require_credentials()
        api_base = "https://graph.facebook.com/v22.0"
        prof = requests.get(
            f"{api_base}/{self.account_id}",
            params={"fields": "username,followers_count,media_count", "access_token": self.access_token},
            timeout=15,
        ).json()

        # 1. 28-day account-level funnel metrics (reach, views, profile_views, follows, saves, shares)
        now_ts = int(datetime.now(timezone.utc).timestamp())
        since_ts = now_ts - 28 * 86400
        funnel = {}
        for m_name, extra in (
            ("reach", {"period": "day", "metric_type": "total_value"}),
            ("views", {"period": "day", "metric_type": "total_value"}),
            ("profile_views", {"period": "day", "metric_type": "total_value"}),
            ("saves", {"period": "day", "metric_type": "total_value"}),
            ("shares", {"period": "day", "metric_type": "total_value"}),
            ("comments", {"period": "day", "metric_type": "total_value"}),
            ("follows_and_unfollows", {"period": "day", "metric_type": "total_value", "breakdown": "follow_type"}),
        ):
            params = {"metric": m_name, "since": since_ts, "until": now_ts, "access_token": self.access_token}
            params.update(extra)
            r = requests.get(f"{api_base}/{self.account_id}/insights", params=params, timeout=15).json()
            if "data" in r and r["data"]:
                funnel[m_name] = r["data"][0].get("total_value", {})

        # 2. Fetch recent media items & probe available Reels insights once
        media_res = requests.get(
            f"{api_base}/{self.account_id}/media",
            params={
                "fields": "id,media_type,media_product_type,caption,timestamp,like_count,comments_count,permalink",
                "limit": limit,
                "access_token": self.access_token,
            },
            timeout=20,
        ).json()
        items = media_res.get("data", [])
        reels = [m for m in items if m.get("media_type") == "VIDEO" or m.get("media_product_type") == "REELS"]

        candidate_metrics = (
            "views",
            "reach",
            "saved",
            "shares",
            "total_interactions",
            "ig_reels_avg_watch_time",
            "ig_reels_video_view_total_time",
            "reels_skip_rate",
        )
        supported = []
        permission_error = None
        if reels:
            probe_id = reels[0]["id"]
            for metric in candidate_metrics:
                sr = requests.get(
                    f"{api_base}/{probe_id}/insights",
                    params={"metric": metric, "access_token": self.access_token},
                    timeout=15,
                ).json()
                if "data" in sr and sr["data"]:
                    supported.append(metric)
                elif "error" in sr and sr["error"].get("code") == 10:
                    permission_error = sr["error"].get("message")
                    break

        metric_str = ",".join(supported)

        def _pull_item(m):
            parsed = {}
            if supported:
                ins = requests.get(
                    f"{api_base}/{m['id']}/insights",
                    params={"metric": metric_str, "access_token": self.access_token},
                    timeout=15,
                ).json()
                if "error" in ins:
                    for sm in supported:
                        sr = requests.get(
                            f"{api_base}/{m['id']}/insights",
                            params={"metric": sm, "access_token": self.access_token},
                            timeout=12,
                        ).json()
                        if "data" in sr and sr["data"]:
                            parsed[sm] = sr["data"][0]["values"][0]["value"]
                else:
                    for row in ins.get("data", []):
                        parsed[row["name"]] = row["values"][0]["value"]
            return {
                "id": m["id"],
                "timestamp": m.get("timestamp"),
                "likes": m.get("like_count", 0),
                "comments": m.get("comments_count", 0),
                "caption_head": (m.get("caption") or "").strip().splitlines()[0][:70] if m.get("caption") else "",
                "permalink": m.get("permalink"),
                "insights": parsed,
            }

        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            rows = list(ex.map(_pull_item, reels))

        print(f"@{prof.get('username', '?')} | Followers={prof.get('followers_count')} | Reels={len(rows)}")
        if funnel:
            f_reach = (funnel.get("reach") or {}).get("value", 0)
            f_views = (funnel.get("views") or {}).get("value", 0)
            f_pviews = (funnel.get("profile_views") or {}).get("value", 0)
            f_saves = (funnel.get("saves") or {}).get("value", 0)
            f_shares = (funnel.get("shares") or {}).get("value", 0)
            f_comm = (funnel.get("comments") or {}).get("value", 0)
            f_new = 0
            f_un = 0
            for bd in (funnel.get("follows_and_unfollows") or {}).get("breakdowns", []):
                for res_item in bd.get("results", []):
                    vals = res_item.get("dimension_values") or []
                    if vals == ["FOLLOWER"]:
                        f_new = res_item.get("value", 0)
                    elif vals == ["NON_FOLLOWER"]:
                        f_un = res_item.get("value", 0)
            p_conv = (f_new / f_pviews * 100.0) if f_pviews else 0.0
            p_ctr = (f_pviews / f_reach * 100.0) if f_reach else 0.0
            print(
                f"28d Funnel: reach={f_reach} views={f_views} profile_views={f_pviews} ({p_ctr:.2f}%) "
                f"new_follows=+{f_new}/-{f_un} (profile->follow={p_conv:.1f}%) saves={f_saves} shares={f_shares} comments={f_comm}"
            )

        if permission_error:
            print(f"⚠️ Deep Reels Insights blocked: {permission_error}")
            print("   Action needed: Add 'instagram_manage_insights' permission to Meta Graph API token.")
        else:
            low_skip = [r for r in rows if r["insights"].get("reels_skip_rate") is not None and r["insights"]["reels_skip_rate"] < 50]
            hi_skip = [r for r in rows if r["insights"].get("reels_skip_rate") is not None and r["insights"]["reels_skip_rate"] >= 50]
            if low_skip and hi_skip:
                print(
                    f"Hook Threshold: skip<50% (n={len(low_skip)}) avg_views={sum(r['insights'].get('views',0) for r in low_skip)/len(low_skip):.0f} "
                    f"vs skip>=50% (n={len(hi_skip)}) avg_views={sum(r['insights'].get('views',0) for r in hi_skip)/len(hi_skip):.0f}"
                )
            for r in rows[:15]:
                ins = r["insights"]
                avg_s = (ins.get("ig_reels_avg_watch_time", 0) or 0) / 1000.0
                rc = max(1, ins.get("reach", 1))
                ss_pct = (ins.get("saved", 0) + ins.get("shares", 0)) / rc * 100.0
                print(
                    f"  views={ins.get('views','-')} reach={ins.get('reach','-')} "
                    f"likes={r['likes']} saved={ins.get('saved','-')} shares={ins.get('shares','-')} "
                    f"ss={ss_pct:.2f}% avg_watch={avg_s:.1f}s skip={ins.get('reels_skip_rate','-')}% | {r['caption_head']}"
                )
        return {"profile": prof, "funnel_28d": funnel, "supported_metrics": supported, "permission_error": permission_error, "reels": rows}

    def generate_weekly_report(
        self,
        limit=50,
        history_file="data/ig_growth_history.json",
        report_file="data/weekly_ig_report.md",
        notify=False,
        ntfy_topic="mufithoca_matematik_bildirim",
    ):
        """Pull live insights, compute Wox vs Maarif 9:16 vs 4:5 A/B comparison, persist trend log & optional ntfy alert."""
        data = self.fetch_reels_insights(limit=limit)
        prof = data["profile"]
        funnel = data["funnel_28d"]
        reels = data["reels"]

        maarif_state = self._load_json_file(self.maarif_state_file, {})
        maarif_fmt_by_id = {
            str(p.get("post_id")): p.get("format", "video_4x5")
            for p in maarif_state.get("published_posts", [])
            if p.get("post_id")
        }

        buckets = {"WOX_9x16": [], "MAARIF_9x16": [], "MAARIF_4x5": [], "OTHER_REELS": []}
        for r in reels:
            pid = str(r["id"])
            head = r.get("caption_head") or ""
            if pid in maarif_fmt_by_id:
                fmt = maarif_fmt_by_id[pid]
                buckets["MAARIF_9x16" if "9x16" in fmt else "MAARIF_4x5"].append(r)
            elif head.startswith("🎬 MAARİF") or "SINIF MATEMATİK" in head:
                buckets["MAARIF_4x5"].append(r)
            elif head.startswith("📐"):
                buckets["WOX_9x16"].append(r)
            else:
                buckets["OTHER_REELS"].append(r)

        def _agg(items):
            if not items:
                return None
            n = len(items)
            views = sum(x["insights"].get("views", 0) for x in items)
            reach = sum(x["insights"].get("reach", 0) for x in items)
            saves = sum(x["insights"].get("saved", 0) for x in items)
            shares = sum(x["insights"].get("shares", 0) for x in items)
            comments = sum(x.get("comments", 0) for x in items)
            skips = [x["insights"]["reels_skip_rate"] for x in items if x["insights"].get("reels_skip_rate") is not None]
            watches = [x["insights"]["ig_reels_avg_watch_time"] / 1000.0 for x in items if x["insights"].get("ig_reels_avg_watch_time")]
            return {
                "n": n,
                "avg_views": round(views / n, 1),
                "avg_reach": round(reach / n, 1),
                "ss_pct": round((saves + shares) / max(1, reach) * 100.0, 2),
                "avg_skip": round(sum(skips) / len(skips), 1) if skips else None,
                "avg_watch_s": round(sum(watches) / len(watches), 1) if watches else None,
                "saves": saves,
                "shares": shares,
                "comments": comments,
            }

        summary_by_cat = {k: _agg(v) for k, v in buckets.items() if v}

        f_reach = (funnel.get("reach") or {}).get("value", 0)
        f_views = (funnel.get("views") or {}).get("value", 0)
        f_pviews = (funnel.get("profile_views") or {}).get("value", 0)
        f_saves = (funnel.get("saves") or {}).get("value", 0)
        f_shares = (funnel.get("shares") or {}).get("value", 0)
        f_comm = (funnel.get("comments") or {}).get("value", 0)
        f_new, f_un = 0, 0
        for bd in (funnel.get("follows_and_unfollows") or {}).get("breakdowns", []):
            for res_item in bd.get("results", []):
                vals = res_item.get("dimension_values") or []
                if vals == ["FOLLOWER"]:
                    f_new = res_item.get("value", 0)
                elif vals == ["NON_FOLLOWER"]:
                    f_un = res_item.get("value", 0)

        now_tr = datetime.now(self.TR_TZ)
        today_tr = now_tr.strftime("%Y-%m-%d")
        snap = {
            "date_tr": today_tr,
            "generated_at_tr": now_tr.strftime("%Y-%m-%d %H:%M TSİ"),
            "followers": prof.get("followers_count"),
            "media_count": prof.get("media_count"),
            "funnel_28d": {
                "reach": f_reach,
                "views": f_views,
                "profile_views": f_pviews,
                "profile_ctr_pct": round(f_pviews / max(1, f_reach) * 100.0, 2),
                "new_follows": f_new,
                "unfollows": f_un,
                "net_follows": f_new - f_un,
                "profile_to_follow_pct": round(f_new / max(1, f_pviews) * 100.0, 1),
                "saves": f_saves,
                "shares": f_shares,
                "comments": f_comm,
            },
            "categories": summary_by_cat,
        }

        history = self._load_json_file(history_file, [])
        prev = history[-1] if history and history[-1].get("date_tr") != today_tr else (history[-2] if len(history) >= 2 else None)
        if history and history[-1].get("date_tr") == today_tr:
            history[-1] = snap
        else:
            history.append(snap)
        self._save_json_file(history_file, history)

        delta_f = (snap["followers"] - prev["followers"]) if (prev and prev.get("followers") and snap["followers"]) else 0
        delta_txt = f" ({delta_f:+d} önceki kayda göre)" if prev else ""

        lines = [
            f"# 📊 Haftalık Instagram Performans Raporu (@{prof.get('username', 'mufithocailematematik')})",
            f"*Oluşturulma: {snap['generated_at_tr']}*",
            "",
            "## 1. 28 Günlük Büyüme Hunisi",
            f"- **Takipçi:** `{snap['followers']}`{delta_txt} | **Toplam Gönderi:** `{snap['media_count']}`",
            f"- **Erişim / İzlenme (28g):** `{f_reach:,}` erişim · `{f_views:,}` izlenme",
            f"- **Profil Ziyareti → Takip:** `{f_pviews}` ziyaret (`%{snap['funnel_28d']['profile_ctr_pct']}`) → `+{f_new} / -{f_un}` net `{f_new - f_un:+d}` (**`%{snap['funnel_28d']['profile_to_follow_pct']}` dönüşüm**)",
            f"- **Etkileşim (28g):** `{f_saves}` kaydet · `{f_shares}` paylaşım · `{f_comm}` yorum",
            "",
            "## 2. Format & A/B Kıyaslaması (Wox 9:16 vs Maarif 9:16 vs Maarif 4:5)",
            "| Format | Adet | Ort. İzlenme | Ort. Geçme (Skip) | Ort. İzleme | Kaydet+Paylaş % | Yorum |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
        for cat_name in ("WOX_9x16", "MAARIF_9x16", "MAARIF_4x5", "OTHER_REELS"):
            st = summary_by_cat.get(cat_name)
            if not st:
                continue
            sk = f"%{st['avg_skip']}" if st["avg_skip"] is not None else "-"
            wt = f"{st['avg_watch_s']}s" if st["avg_watch_s"] is not None else "-"
            lines.append(
                f"| `{cat_name}` | {st['n']} | {st['avg_views']} | {sk} | {wt} | %{st['ss_pct']} | {st['comments']} |"
            )

        top_reels = sorted(reels, key=lambda x: x["insights"].get("views", 0), reverse=True)[:5]
        lines.extend(["", "## 3. En Yüksek İzlenen 5 Reels"])
        for r in top_reels:
            ins = r["insights"]
            lines.append(
                f"- **{ins.get('views', 0)} izlenme** (skip `%{ins.get('reels_skip_rate', '-')}`, "
                f"kaydet `{ins.get('saved', 0)}`, paylaşım `{ins.get('shares', 0)}`, yorum `{r.get('comments', 0)}`) — {r['caption_head']}"
            )

        os.makedirs(os.path.dirname(report_file) or ".", exist_ok=True)
        with open(report_file, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        print(f"📝 Weekly report saved: {report_file} & {history_file}")

        if notify and ntfy_topic:
            try:
                m9 = summary_by_cat.get("MAARIF_9x16")
                m4 = summary_by_cat.get("MAARIF_4x5")
                wx = summary_by_cat.get("WOX_9x16")
                msg_parts = [
                    f"Takipci: {snap['followers']}{delta_txt}",
                    f"28g Erisim: {f_reach:,} | Profil->Takip: %{snap['funnel_28d']['profile_to_follow_pct']} (+{f_new}/-{f_un})",
                    f"Kaydet: {f_saves} | Paylasim: {f_shares} | Yorum: {f_comm}",
                ]
                if wx:
                    msg_parts.append(f"Wox 9:16 (n={wx['n']}): {wx['avg_views']} izlenme, skip %{wx['avg_skip']}")
                if m9:
                    msg_parts.append(f"Maarif 9:16 (n={m9['n']}): {m9['avg_views']} izlenme, skip %{m9['avg_skip']}")
                if m4:
                    msg_parts.append(f"Maarif 4:5 (n={m4['n']}): {m4['avg_views']} izlenme, skip %{m4['avg_skip']}")
                requests.post(
                    f"https://ntfy.sh/{ntfy_topic}",
                    data="\n".join(msg_parts).encode("utf-8"),
                    headers={"Title": "Haftalik IG Raporu (@mufithocailematematik)", "Tags": "bar_chart,chart_with_upwards_trend"},
                    timeout=10,
                )
                print(f"📲 Weekly summary pushed via ntfy.sh/{ntfy_topic}")
            except Exception as nerr:
                print(f"⚠️ ntfy bildirimi gönderilemedi: {nerr}")

        return snap

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Instagram Daily Campaign Publisher")
    parser.add_argument("--video", action="store_true", help="Also generate and publish Reels video")
    parser.add_argument("--day", type=int, default=None, help="Force specific day number")
    parser.add_argument("--short-video", default=None, help="Publish a standalone <60s 9:16 MP4 video directly to Instagram Stories")
    parser.add_argument("--next-short", action="store_true", help="Publish the next queued short video from data/short_video_state.json")
    parser.add_argument("--force-short", action="store_true", help="Allow publishing short video story even if already published today")
    parser.add_argument("--reconcile-short-state", default=None, help="Merge a saved local short_video_state.json onto current short_video_state.json")
    parser.add_argument("--github-cdn", action="store_true", help="Commit & push --short-video asset to GitHub CDN before publishing")
    parser.add_argument("--maarif-post", action="store_true", help="Generate & publish daily 9-12 Maarif Matematik animated video")
    parser.add_argument("--maarif-dry-run", action="store_true", help="Render Maarif video & caption locally without publishing")
    parser.add_argument("--maarif-num", type=int, default=None, help="Override Maarif post_num (1-84)")
    parser.add_argument("--maarif-aspect", choices=["9x16", "4x5"], default="9x16", help="Maarif video aspect ratio (default: 9x16 Reels A/B)")
    parser.add_argument("--maarif-force", action="store_true", help="Allow publishing even if already published today")
    parser.add_argument("--location-query", default="Antalya", help="Instagram geo-tag place name (default: Antalya)")
    parser.add_argument("--location-id", default=None, help="Explicit Meta Facebook Place Page ID for Instagram location")
    parser.add_argument("--no-location", action="store_true", help="Disable attaching location_id on Instagram Feed post")
    parser.add_argument("--insights", action="store_true", help="Fetch Reels insights (views, reach, watch time, skip rate, saves)")
    parser.add_argument("--weekly-report", action="store_true", help="Generate weekly Markdown + JSON growth & A/B report")
    parser.add_argument("--notify", action="store_true", help="Send summary push notification via ntfy.sh with --weekly-report")
    args = parser.parse_args()

    publisher = InstagramPublisher()

    try:
        if args.reconcile_short_state:
            remote_state = publisher.load_short_video_state()
            local_state = publisher._load_json_file(args.reconcile_short_state, {})
            merged = publisher.merge_short_video_states(remote_state, local_state)
            publisher.save_short_video_state(merged)
            print(
                f"Merged short_video_state.json (published={len(merged['published_history'])}, "
                f"queued={len(merged['queue'])}, last_date_tr={merged['last_published_date_tr']})"
            )
        elif args.maarif_post or args.maarif_dry_run:
            publisher.run_daily_maarif_post(
                post_num=args.maarif_num,
                dry_run=args.maarif_dry_run,
                force=args.maarif_force,
                location_query=None if args.no_location else args.location_query,
                location_id=None if args.no_location else args.location_id,
                use_github_cdn=True,
                aspect=args.maarif_aspect,
            )
        elif args.weekly_report:
            publisher.generate_weekly_report(notify=args.notify)
        elif args.insights:
            publisher.fetch_reels_insights()
        elif args.short_video:
            publisher.publish_video_story(args.short_video, use_github_cdn=args.github_cdn)
        elif args.next_short:
            publisher.run_next_short_video(use_github_cdn=args.github_cdn, force=args.force_short)
        else:
            if args.day is not None:
                state = publisher.load_state()
                state["current_day"] = args.day
                publisher.save_state(state)
            publisher.run_daily_publish(publish_video=args.video, force_short=args.force_short)
    except Exception as e:
        print("\n" + "="*50)
        print(f"FATAL ERROR IN PUBLISHER: {e}")
        traceback.print_exc()
        print("="*50 + "\n")
        sys.exit(1)
