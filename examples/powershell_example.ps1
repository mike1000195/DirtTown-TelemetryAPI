# Prints speed and revs twice a second.
while ($true) {
    try {
        $m = (Invoke-RestMethod 'http://127.0.0.1:8156/api/v1/state' -TimeoutSec 2).machine
        if ($m) { '{0}: {1:N1} km/h, {2} rpm' -f $m.id, ($m.speed_mps * 3.6), $m.rpm }
        else { 'Not in a machine' }
    } catch { 'Dirt Town is not running'; Start-Sleep 2 }
    Start-Sleep -Milliseconds 500
}
