import struct

def write_midi_file(filename="test.mid"):
    # Standard MIDI File Type 0
    header = b'MThd' + struct.pack('>IHHH', 6, 0, 1, 480)
    
    track_data = bytearray()
    
    # Meta event: Set Tempo (120 bpm)
    track_data.extend(b'\x00\xff\x51\x03\x07\xa1\x20')
    
    # Time Signature 4/4
    track_data.extend(b'\x00\xff\x58\x04\x04\x02\x18\x08')

    # 비행기 멜로디 (단선율, 단노트 구성, 코드 없음, 동시 노트 없음)
    # 미(64), 파(65), 솔(67), 레(62), 도(60)
    notes = [
        (64, 480), (64, 480), (65, 480), (67, 480),  # 미 미 파 솔
        (67, 480), (65, 480), (64, 480), (62, 480),  # 솔 파 미 레
        (60, 480), (60, 480), (62, 480), (64, 480),  # 도 도 레 미
        (64, 720), (62, 240), (62, 960)              # 미 레 레
    ]
    
    def write_var_len(val):
        buf = bytearray()
        buf.append(val & 0x7F)
        val >>= 7
        while val > 0:
            buf.insert(0, (val & 0x7F) | 0x80)
            val >>= 7
        return buf

    for note, duration in notes:
        # Note On
        track_data.extend(b'\x00')
        track_data.extend(bytes([0x90, note, 80]))
        
        # Note Off
        track_data.extend(write_var_len(duration))
        track_data.extend(bytes([0x80, note, 0]))

    # End of Track meta event
    track_data.extend(b'\x00\xff\x2f\x00')
    
    track_chunk = b'MTrk' + struct.pack('>I', len(track_data)) + track_data
    
    with open(filename, 'wb') as f:
        f.write(header + track_chunk)

write_midi_file('test.mid')
print("test.mid 생성 완료")