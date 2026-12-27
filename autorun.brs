' BrightSign single-file player | Save as SD:/autorun.brs
Sub Main()
    ' USER SETTINGS
    movie = "SD:/video.mp4"
    repeatVideo = true          ' false plays once, then waits for a reboot
    viewMode = "FillScreenAndCentered"  ' Or "LetterboxedAndCentered" to avoid cropping
    audioRoute = "both"         ' both, hdmi, analog, mute
    volumePercent = 100         ' 0 to 100. Start with low speaker gain.
    retryMs = 3000              ' Only used on failure or unexpected end

    ' Keep the existing HDMI timing. Do not force a display mode on boot.
    port = CreateObject("roMessagePort")
    player = CreateObject("roVideoPlayer")
    player.SetPort(port)
    player.SetViewMode(viewMode)

    outputs = []
    if audioRoute = "hdmi" or audioRoute = "both" then
        hdmi = CreateObject("roAudioOutput", "HDMI")
        if hdmi <> invalid then outputs.Push(hdmi)
    end if
    if audioRoute = "analog" or audioRoute = "both" then
        analog = CreateObject("roAudioOutput", "Analog")
        if analog <> invalid then outputs.Push(analog)
    end if
    if outputs.Count() > 0 then
        player.SetPcmAudioOutputs(outputs)
    else
        volumePercent = 0
    end if
    player.SetVolume(volumePercent)

    ' Let the decoder loop internally. No scripted delay between normal passes.
    if repeatVideo then
        player.SetLoopMode("AlwaysLoop")
    else
        player.SetLoopMode("NoLoop")
    end if
    while true
        if player.PlayFile(movie) then
            while true
                msg = wait(0, port)
                if type(msg) = "roVideoEvent" then
                    code = msg.GetInt()
                    if code = 8 and not repeatVideo then
                        player.Stop()
                        while true
                            sleep(60000)
                        end while
                    end if
                    if code = 8 or code = 16 then exit while
                end if
            end while
            player.Stop()
        end if
        print "Playback interrupted. Check "; movie
        sleep(retryMs)
    end while
End Sub
