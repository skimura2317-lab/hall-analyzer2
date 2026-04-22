from app.services.db import init_db, insert_rows, get_counts, upsert_event_alias

SAMPLE_ROWS = [
    {"play_date":"2026-04-20","hall_name":"マルハン伊勢崎","machine_name":"北斗の拳","unit_no":"101","diff":3200,"event_name":"7のつく日"},
    {"play_date":"2026-04-20","hall_name":"マルハン伊勢崎","machine_name":"北斗の拳","unit_no":"102","diff":2800,"event_name":"7の日"},
    {"play_date":"2026-04-20","hall_name":"マルハン伊勢崎","machine_name":"北斗の拳","unit_no":"103","diff":2500,"event_name":"七のつく日"},
    {"play_date":"2026-04-20","hall_name":"マルハン伊勢崎","machine_name":"ヴヴヴ","unit_no":"201","diff":-1200,"event_name":"7のつく日"},
    {"play_date":"2026-04-20","hall_name":"マルハン伊勢崎","machine_name":"ヴヴヴ","unit_no":"202","diff":1800,"event_name":"7の日"},
    {"play_date":"2026-04-20","hall_name":"マルハン伊勢崎","machine_name":"ヴヴヴ","unit_no":"203","diff":2100,"event_name":"七のつく日"},
    {"play_date":"2026-04-20","hall_name":"マルハン伊勢崎","machine_name":"からくりサーカス","unit_no":"301","diff":-800,"event_name":"7のつく日"},
    {"play_date":"2026-04-20","hall_name":"マルハン伊勢崎","machine_name":"からくりサーカス","unit_no":"302","diff":900,"event_name":"7の日"},
    {"play_date":"2026-04-20","hall_name":"マルハン伊勢崎","machine_name":"からくりサーカス","unit_no":"303","diff":1300,"event_name":"七のつく日"},
    {"play_date":"2026-04-27","hall_name":"マルハン伊勢崎","machine_name":"北斗の拳","unit_no":"111","diff":2400,"event_name":"7のつく日"},
    {"play_date":"2026-04-27","hall_name":"マルハン伊勢崎","machine_name":"北斗の拳","unit_no":"112","diff":2100,"event_name":"7の日"},
    {"play_date":"2026-04-27","hall_name":"マルハン伊勢崎","machine_name":"北斗の拳","unit_no":"113","diff":1700,"event_name":"七のつく日"},
    {"play_date":"2026-04-27","hall_name":"マルハン伊勢崎","machine_name":"ヴヴヴ","unit_no":"221","diff":-1000,"event_name":"7のつく日"},
    {"play_date":"2026-04-27","hall_name":"マルハン伊勢崎","machine_name":"ヴヴヴ","unit_no":"222","diff":1200,"event_name":"7の日"},
    {"play_date":"2026-04-27","hall_name":"マルハン伊勢崎","machine_name":"ヴヴヴ","unit_no":"223","diff":1600,"event_name":"七のつく日"},
    {"play_date":"2026-04-21","hall_name":"BIGMARCH伊勢崎","machine_name":"ジャグラー","unit_no":"401","diff":600,"event_name":"9のつく日"},
    {"play_date":"2026-04-21","hall_name":"BIGMARCH伊勢崎","machine_name":"ジャグラー","unit_no":"402","diff":900,"event_name":"9の日"},
    {"play_date":"2026-04-21","hall_name":"BIGMARCH伊勢崎","machine_name":"ジャグラー","unit_no":"403","diff":1200,"event_name":"九のつく日"},
    {"play_date":"2026-04-21","hall_name":"BIGMARCH伊勢崎","machine_name":"モンキーターン","unit_no":"501","diff":-500,"event_name":"9のつく日"},
    {"play_date":"2026-04-21","hall_name":"BIGMARCH伊勢崎","machine_name":"モンキーターン","unit_no":"502","diff":2200,"event_name":"9の日"},
    {"play_date":"2026-04-21","hall_name":"BIGMARCH伊勢崎","machine_name":"モンキーターン","unit_no":"503","diff":1700,"event_name":"九のつく日"},
]

def main():
    init_db()
    upsert_event_alias("7の日", "7のつく日")
    upsert_event_alias("七のつく日", "7のつく日")
    upsert_event_alias("9の日", "9のつく日")
    upsert_event_alias("九のつく日", "9のつく日")
    counts = get_counts()
    if counts["record_count"] == 0:
        insert_rows(SAMPLE_ROWS)

if __name__ == "__main__":
    main()
