import os
import music21
from music21 import converter, stream, chord, note, roman, key

# ==========================================
# 1. MuseScore 경로 설정 (환경에 맞게 수정)
# ==========================================
MUSESCORE_PATH = r'C:\Program Files\MuseScore 4\bin\MuseScore4.exe'

# 경로가 실제 존재하는지 확인 후 music21 환경 설정
if os.path.exists(MUSESCORE_PATH):
    music21.environment.set('musicxmlPath', MUSESCORE_PATH)
    music21.environment.set('musescoreDirectPNGPath', MUSESCORE_PATH)
    HAS_MUSESCORE = True
else:
    HAS_MUSESCORE = False
    print(f"[경고] MuseScore를 찾을 수 없습니다: {MUSESCORE_PATH}")
    print("[안내] score.show() 대신 결과 파일(.musicxml / .mid)로 저장합니다.\n")


def visualize_melody_with_chords(input_file):
    # 1. MIDI 파일 로드
    s = converter.parse(input_file)
    melody_part = s.parts[0]
    
    # 2. 조성 분석
    try:
        k = s.analyze('key')
        print(f"분석된 조성(Key): {k}")
    except Exception:
        k = key.Key('C')
        print("조성 분석 실패 -> 기본값 C Major로 설정")
    
    # 3. 악보용 스코어 객체 생성
    score = stream.Score()
    score.insert(0, melody_part) # 멜로디 파트 삽입
    
    # 4. 각 마디별 코드 분석 및 가사(Lyric)로 코드 표시
    for m in melody_part.measures(0, None):
        if not isinstance(m, stream.Measure):
            continue

        # 마디 내 음표 객체들을 추출합니다.
        notes_in_measure = [n for n in m.flatten().notes if isinstance(n, note.Note)]
        
        # 음표가 없으면 다음 마디로 넘어갑니다.
        if not notes_in_measure:
            continue
            
        # 코드 분석을 위해 음높이만 추출합니다.
        note_pitches = [n.pitch for n in notes_in_measure]
        
        try:
            # 음높이로 코드를 생성하고 조성(key)을 바탕으로 로마 숫자를 분석합니다.
            c = chord.Chord(note_pitches)
            rn = roman.romanNumeralFromChord(c, k)
            
            # 5. 코드 기호 생성 ('figure' 속성 사용)
            chord_symbol = rn.figure
            
            # 마디의 첫 번째 '음표'에 코드 기호를 가사로 추가합니다.
            first_note_in_measure = notes_in_measure[0]
            first_note_in_measure.addLyric(chord_symbol)
            
            print(f"마디 {m.measureNumber}: 멜로디 {[p.name for p in note_pitches]} -> 코드 {chord_symbol}")
        except Exception as e:
            # music21이 코드를 분석할 수 없는 경우 예외 처리
            print(f"마디 {m.measureNumber}: 멜로디 {[p.name for p in note_pitches]} -> 코드 분석 불가 ({e})")

    # 6. 악보 출력 또는 파일 저장
    if HAS_MUSESCORE:
        print("\n[알림] MuseScore를 통해 악보를 렌더링합니다.")
        try:
            score.show() 
        except music21.exceptions21.SubConverterException:
            print("[오류] score.show() 실행 중 문제 발생. 파일 저장으로 대체합니다.")
            score.write('musicxml', fp='output_score.musicxml')
            print("저장 완료: output_score.musicxml")
    else:
        # MuseScore가 없을 경우 안전하게 파일로 저장
        output_file = 'output_score.musicxml'
        score.write('musicxml', fp=output_file)
        print(f"\n[성공] 악보 파일이 저장되었습니다: {output_file}")

    return score


# 실행부
if __name__ == "__main__":
    # test.mid 파일 경로 지정 실행
    visualize_melody_with_chords('test_midi.mid')