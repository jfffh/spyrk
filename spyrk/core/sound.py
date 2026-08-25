import pygame
import math
import pydub
from dataclasses import dataclass
from typing import Any
from .custom_types import *

pygame.init()

def _update_volume(volume:float, target_volume:float, volume_change:float|None, delta_time:milliseconds) -> tuple[float, float]:
    if volume_change != None:
        volume += volume_change * delta_time
        if volume_change < 0:
            if volume < target_volume:
                volume = target_volume
                volume_change = None
        elif volume_change > 0:
            if volume > target_volume:
                volume = target_volume
                volume_change = None
    return volume, volume_change

#wrapper for pygame.Sound
class _Sound:
    __slots__ = ("sound", "target_volume", "volume", "volume_change", "stop_at_zero", "stopped", "play_time", "length", "loops", "volume_factor")
    def __init__(self, sound:pygame.Sound, volume:float = 1):
        self.sound = sound
        self.target_volume = volume
        self.volume = volume
        self.volume_change = None

        self.stop_at_zero = False
        self.stopped = True

        self.play_time = 0
        self.length = self.sound.get_length() * 1000

        self.loops = 0

        self.volume_factor = 1

    def set_volume(self, volume:float):
        self.volume = volume
        self.target_volume = volume
        self.volume_change = None
    
    def change_volume(self, target_volume:float, time:milliseconds):
        self.target_volume = target_volume
        self.volume_change = (target_volume - self.volume) / time * 1000

    def update(self, delta_time:seconds):
        self.volume, self.volume_change = _update_volume(self.volume, self.target_volume, self.volume_change, delta_time)
        self.sound.set_volume(pygame.math.clamp(self.volume * self.volume_factor, 0, 1))
        if self.volume <= 0 and self.stop_at_zero:
            self.sound.stop()
            self.stopped = True

        self.play_time += 1000 * delta_time
        if self.loops != -1:
            if self.play_time > self.length * (1 + self.loops):
                self.sound.stop()
                self.stopped = True
    
    def play(self, start_volume:float, loops:int = 0, fade_in:milliseconds|None = None, target_volume:float|None = None):
        if fade_in == None:
            self.set_volume(start_volume)
            channel = self.sound.play(loops)
        else:
            self.set_volume(start_volume)
            self.change_volume(target_volume, fade_in)
            channel = self.sound.play(loops)
        
        self.loops = loops
        self.stop_at_zero = False
        self.stopped = False
        self.play_time = 0
        return channel

    def stop(self, fade_out:milliseconds|None = None):
        if fade_out == None:
            self.stopped = True
            self.sound.stop()
        else:
            self.change_volume(0, fade_out)
        self.stop_at_zero = True

    @property
    def playing(self):
        return self.stopped == False
    
    @property
    def stopping(self):
        return self.stop_at_zero == True

    def copy(self):
        return _Sound(self.sound.copy(), self.volume)

#for loading a sound from a file
class Sound(_Sound):
    __slots__ = ("file", "sound", "target_volume", "volume", "volume_change", "stop_at_zero", "stopped", "play_time", "length", "loops")
    def __init__(self, file:str, volume:float = 1):
        self.file = file
        super().__init__(pygame.Sound(file), volume)

#for loading in sounds
class SoundSheet:
    def __init__(self):
        self.sounds = {}

    def load_sound(self, name:str, file:str):
        self.sounds[name] = Sound(file)

    def get_sound(self, name:str, copy:bool = True) -> _Sound:
        if copy:
            return self.sounds[name].copy()
        else:
            return self.sounds[name]
    
#for handling and controlling groups of channels
class SoundManager:
    class _ChannelData:
        __slots__ = ("volume", "target_volume", "volume_change", "paused")
        def __init__(self, volume:float):
            self.volume = volume
            self.target_volume = volume
            self.volume_change = None
            self.paused = False

        def set_volume(self, volume:float):
            self.volume = volume
            self.target_volume = volume
        
        def change_volume(self, target_volume:float, time:int):
            self.target_volume = target_volume
            self.volume_change = (target_volume - self.volume) / time * 1000
        
        def update(self, delta_time:float):
            self.volume, self.volume_change = _update_volume(self.volume, self.target_volume, self.volume_change, delta_time)
        
        def pause(self):
            self.paused = True
        
        def unpause(self):
            self.paused = False

    class _Music:
        __slots__ = ("file", "file_name", "target_volume", "volume", "volume_change", "loops", "stop_at_zero", "stopped", "paused")
        def __init__(self):
            self.file = None
            self.file_name = None
            self.target_volume = 0
            self.volume = 0
            self.volume_change = 0
            self.loops = 0

            self.stop_at_zero = False
            self.stopped = True

            self.paused = False

        def play(self, file:str, start_volume:float, loops:int = 0, fade_in:milliseconds|None = None, target_volume:float|None = None):
            if self.file != file:
                pygame.mixer.music.load(file)
                self.file = file
                self.file_name = self.get_name_of_file(file)

            if fade_in == None:
                self.set_volume(start_volume)
            else:
                self.set_volume(start_volume)
                self.change_volume(target_volume, fade_in)

            self.loops = loops
            self.stop_at_zero = False
            self.stopped = False

            pygame.mixer.music.play(loops)
        
        def set_volume(self, volume:float):
            self.volume = volume
            self.target_volume = volume
        
        def change_volume(self, target_volume:float, time:milliseconds):
            self.target_volume = target_volume
            self.volume_change = (target_volume - self.volume) / time * 1000

        def update(self, delta_time:seconds):
            self.volume, self.volume_change = _update_volume(self.volume, self.target_volume, self.volume_change, delta_time)
            
            pygame.mixer.music.set_volume(self.volume)

            if self.volume == 0 and self.stop_at_zero:
                pygame.mixer.music.stop()
                pygame.mixer.music.unload()
                self.file = None
                self.file_name = None
                self.stopped = True

        def stop(self, fade_out:milliseconds|None = None):
            if fade_out == None:
                pygame.mixer.music.stop()
                pygame.mixer.music.unload()
                self.file = None
                self.file_name = None
                self.stopped = True
            else:
                self.change_volume(0, fade_out)
            self.stop_at_zero = True

        @property
        def playing(self):
            return self.stopped == False
        
        @property
        def stopping(self):
            return self.stop_at_zero == True

        def get_name_of_file(self, file:str):
            file_parts = file.split("/")
            file_name = file_parts[len(file_parts) - 1]
            if file_name.endswith(".ogg"):
                file_name = file_name.removesuffix(".ogg")
            if file_name.endswith(".mp3"):
                file_name = file_name.removesuffix(".mp3")
            if file_name.endswith(".wav"):
                file_name = file_name.removesuffix(".wav")
            return file_name

        def pause(self):
            self.paused = True
            pygame.mixer.music.pause()

        def unpause(self):
            self.paused = False
            pygame.mixer.music.unpause()

    def __init__(self, channels:int, default_channel_volume:float, master_volume:float = 1, minimum_volume:int = 0.1):
        pygame.mixer.set_num_channels(channels)
        self.channels:dict[pygame.Channel:str] = {}
        self.channels_data:dict[str:SoundManager._ChannelData] = {}
        self.playing_sounds:list[Sound] = []
        self.sound_channels:dict[Sound:pygame.Channel] = {}
        self.named_playing_sounds:dict[str:Sound] = {}

        self.default_channel_volume = default_channel_volume

        self.paused = False

        self.master_volume = master_volume
        self.target_master_volume = master_volume
        self.master_volume_change = None

        self.minimum_volume = minimum_volume

        self.music = SoundManager._Music()

    def set_channel_type_volume(self, channel_type:str, volume:float):
        if not channel_type in self.channels_data:
            self.channels_data[channel_type] = SoundManager.channel_data(self.default_channel_volume)
        self.channels_data[channel_type].set_volume(volume)

    def change_channel_type_volume(self, channel_type:str, target_volume:float, time:milliseconds):
        if not channel_type in self.channels_data:
            self.channels_data[channel_type] = SoundManager._ChannelData(self.default_channel_volume)
        self.channels_data[channel_type].change_volume(target_volume, time)

    def set_master_volume(self, volume:float):
        self.master_volume = volume

    def change_master_volume(self, target_volume:float, time:milliseconds):
        self.target_master_volume = target_volume
        self.master_volume_change = (target_volume - self.master_volume) / time * 1000
    
    def update_channel_with_channel_data(self, channel_type:str, channel:pygame.Channel):
        if not channel_type in self.channels_data:
            self.channels_data[channel_type] = SoundManager._ChannelData(self.default_channel_volume)
        channel.set_volume(self.channels_data[channel_type].volume * self.master_volume)

    def play_sound(self, channel_type:str, sound:Sound, start_volume:float, loops:int = 0, fade_in:milliseconds|None = None, target_volume:float|None = None):
        if target_volume == None:
            if start_volume < self.minimum_volume:
                return
        else:
            if target_volume < self.minimum_volume:
                return
        channel = sound.play(start_volume, loops, fade_in, target_volume)
        self.channels[channel] = channel_type
        self.sound_channels[sound] = channel
        self.playing_sounds.append(sound)
        self.update_channel_with_channel_data(channel_type, channel)

    def play_named_sound(self, channel_type:str, sound_name:Any, sound:Sound, start_volume:float, loops:int = 0, fade_in:milliseconds|None = None, target_volume:float|None = None, single:bool = False):
        if target_volume == None:
            if start_volume < self.minimum_volume:
                return
        else:
            if target_volume < self.minimum_volume:
                return
        if single:
            if sound_name not in self.named_playing_sounds:
                channel = sound.play(start_volume, loops, fade_in, target_volume)
                self.channels[channel] = channel_type
                self.sound_channels[sound] = channel
                self.named_playing_sounds[sound_name] = sound
                self.update_channel_with_channel_data(channel_type, channel)
        else:
            channel = sound.play(start_volume, loops, fade_in, target_volume)
            self.channels[channel] = channel_type
            self.named_playing_sounds[sound_name] = sound
            self.sound_channels[sound] = channel
            self.update_channel_with_channel_data(channel_type, channel)

    def update(self, delta_time:seconds):
        if self.master_volume_change != None:
            self.master_volume += self.master_volume_change * delta_time
            if self.master_volume_change < 0:
                if self.master_volume < self.target_master_volume:
                    self.master_volume = self.target_master_volume
                    self.master_volume_change = None
            elif self.master_volume_change > 0:
                if self.master_volume > self.target_master_volume:
                    self.master_volume = self.target_master_volume
                    self.master_volume_change = None

        for channel_data in self.channels_data.values():
            if channel_data.paused == False:
                channel_data.update(delta_time)
        
        for channel in self.channels:
            channel_type = self.channels[channel]
            channel_data:SoundManager._ChannelData = self.channels_data[channel_type]
            if channel_data.paused == False:
                channel.unpause()
            channel.set_volume(channel_data.volume * self.master_volume)

        for sound in self.playing_sounds.copy():
            sound_channel = self.sound_channels[sound]
            channel_type = self.channels[sound_channel]
            if self.channels_data[channel_type].paused == False:
                sound.update(delta_time)
                if sound.stopped:
                    self.playing_sounds.remove(sound)
                    del self.sound_channels[sound]
        
        for sound_name, sound in self.named_playing_sounds.copy().items():
            sound_channel = self.sound_channels[sound]
            channel_type = self.channels[sound_channel]
            if self.channels_data[channel_type].paused == False:
                if sound.stopped == False:
                    sound.update(delta_time)
                if sound.stopped:
                    del self.named_playing_sounds[sound_name]
                    del self.sound_channels[sound]
    
        for channel in self.channels.copy():
            if channel.get_busy() == False and self.channels_data[self.channels[channel]].paused == False and channel not in self.sound_channels.values():
                del self.channels[channel]
        
        self.music.update(delta_time)
        if not self.music.paused:
            pygame.mixer.music.set_volume(self.music.volume * self.master_volume)

    def pause_all(self):
        for channel_data in self.channels_data.values():
            channel_data.pause()
        for channel in self.channels:
            channel.pause()
        self.music.pause()
        self.paused = True

    def pause_channels(self, channel_types:str):
        for channel_type in channel_types:
            if channel_type in self.channels_data:
                self.channels_data[channel_type].pause()
                for channel in self.channels:
                    if self.channels[channel] == channel_type:
                        channel.pause()
        
    def unpause_all(self):
        for channel_data in self.channels_data.values():
            channel_data.unpause()
        for channel in self.channels:
            channel.unpause()
        self.music.unpause()
        self.paused = False

    def unpause_channels(self, channel_types:str):
        for channel_type in channel_types:
            if channel_type in self.channels_data:
                self.channels_data[channel_type].unpause()
                for channel in self.channels:
                    if self.channels[channel] == channel_type:
                        channel.unpause()

    def play_music(self, file:str, start_volume:float, loops:int = 0, fade_in:milliseconds|None = None, target_volume:float|None = None):
        self.music.play(file, start_volume, loops, fade_in, target_volume)
    
    def stop_music(self, fade_out:milliseconds|None = None):
        self.music.stop(fade_out)

    def pause_music(self):
        self.music.pause()

    def unpause_music(self):
        self.music.unpause()

    def stop_named_sound(self, sound_name:Any, fade_out:milliseconds|None = None):
        if sound_name in self.named_playing_sounds:
            self.named_playing_sounds[sound_name].stop(fade_out)

    def stop_sounds_in_channel_type(self, channel_type:str, fade_out:milliseconds|None = None):
        for sound in self.sound_channels:
            if self.channels[self.sound_channels[sound]] == channel_type:
                sound.stop(fade_out)
    
    def stop_all_sounds(self, fade_out:milliseconds|None = None):
        for sound in self.playing_sounds:
            sound.stop(fade_out)
        for sound in self.named_playing_sounds.values():
            sound.stop(fade_out)

    def get_named_sound(self, sound_name:Any) -> _Sound:
        if sound_name in self.named_playing_sounds:
            return self.named_playing_sounds[sound_name]
        else:
            return None

    @property
    def playing_music(self):
        return self.music.playing

#for handling dynamic audio
class DynamicSoundManager:
    @dataclass
    class DynamicSound:
        sound:_Sound
        object:Any

    def __init__(self, sound_manager:SoundManager, listening_distance:int|float):
        self.sound_manager = sound_manager
        self.listening_position = (0, 0)
        self.listening_distance = listening_distance

        self.sounds:list[DynamicSoundManager.DynamicSound] = []

    def set_listening_position(self, position:vector2):
        self.listening_position = position

    def play_sound_at_position(self, channel_type:str, object:Any, sound:Sound, start_volume:float, loops:int = 0, fade_in:milliseconds|None = None, target_volume:float|None = None):
        distance_to_listening_position = math.dist(object.position, self.listening_position)
        if distance_to_listening_position <= self.listening_distance:
            volume_factor = 1 - (distance_to_listening_position / self.listening_distance)
            self.sounds.append(DynamicSoundManager.DynamicSound(sound, object))
            self.sound_manager.play_sound(channel_type, sound, start_volume * volume_factor, loops, fade_in, target_volume)

    def update(self):
        for sound in self.sounds:
            if sound.sound.stopped:
                self.sounds.remove(sound)

        for sound in self.sounds:
            distance_to_listening_position = math.dist(sound.object.position, self.listening_position)
            if distance_to_listening_position <= self.listening_distance:
                sound.sound.volume_factor = 1 - (distance_to_listening_position / self.listening_distance)
            else:
                sound.sound.volume_factor = 0
            
def _from_sound_to_audiosegment(sound:pygame.Sound):
    raw_data = sound.get_raw()
    frequency, format, channels = pygame.mixer.get_init()
    sample_width = abs(format) // 8
    return pydub.AudioSegment(
        data=raw_data,
        sample_width=sample_width,
        frame_rate=frequency,
        channels=channels
    )

#for shifting pitch
def shift_pitch(sound:_Sound|Sound, semitone_shift:int, new_sound:bool = False):
    audiosegment = _from_sound_to_audiosegment(sound.sound)
    octaves = semitone_shift / 12
    new_sample_rate = int(audiosegment.frame_rate * (2.0 ** octaves))
    shifted_audiosegment = audiosegment._spawn(audiosegment.raw_data, overrides={"frame_rate": new_sample_rate})
    output_audiosegment = shifted_audiosegment.set_frame_rate(audiosegment.frame_rate)
    if new_sound:
        return _Sound(pygame.Sound(output_audiosegment.raw_data))
    else:
        sound.sound = pygame.Sound(output_audiosegment.raw_data)
        return sound
