from music21 import converter, stream, chord, note, roman, key

def visualize_melody_with_chords(input_file):
    # 1. MIDI 파일 로드
    s = converter.parse(input_file)
    melody_part = s.parts[0]
    
    # 2. 조성 분석
    try:
        k = s.analyze('key')
    except:
        k = key.Key('C')
    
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
            
            # 5. 코드 기호 생성 (오류 수정)
            # 'romanNumeralAlone' 속성은 존재하지 않으므로 'figure'를 사용합니다.
            chord_symbol = rn.figure
            
            # 마디의 첫 번째 '음표'에 코드 기호를 가사로 추가합니다.
            first_note_in_measure = notes_in_measure[0]
            first_note_in_measure.addLyric(chord_symbol)
            
            print(f"마디 {m.measureNumber}: 멜로디 {[p.name for p in note_pitches]} -> 코드 {chord_symbol}")
        except roman.RomanNumeralException:
            # music21이 코드를 분석할 수 없는 경우 예외가 발생할 수 있습니다.
            print(f"마디 {m.measureNumber}: 멜로디 {[p.name for p in note_pitches]} -> 코드 분석 불가")

    # 6. 악보 출력
    print("\n[알림] 악보 렌더링 준비 완료. score.show()를 호출합니다.")
    score.show() 
    return score

# 실행부
if __name__ == "__main__":
    # 파일 경로를 적절히 수정하세요
    visualize_melody_with_chords('test.mid')
    print("사용법: visualize_melody_with_chords('파일경로.mid')를 실행하세요.")