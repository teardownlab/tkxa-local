param([Parameter(Mandatory)][ipaddress]$LocalIP)
$udp = [Net.Sockets.UdpClient]::new([Net.IPEndPoint]::new($LocalIP,0))
try {
 $udp.Ttl = 1
 $udp.Client.ReceiveTimeout = 500
 $id = "uuid:$([guid]::NewGuid())"
 $query = @"
<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope" xmlns:a="http://schemas.xmlsoap.org/ws/2004/08/addressing" xmlns:d="http://schemas.xmlsoap.org/ws/2005/04/discovery" xmlns:n="http://www.onvif.org/ver10/network/wsdl">
<s:Header><a:MessageID>$id</a:MessageID><a:To>urn:schemas-xmlsoap-org:ws:2005:04:discovery</a:To><a:Action>http://schemas.xmlsoap.org/ws/2005/04/discovery/Probe</a:Action></s:Header>
<s:Body><d:Probe><d:Types>n:NetworkVideoTransmitter</d:Types></d:Probe></s:Body></s:Envelope>
"@
 $bytes = [Text.Encoding]::UTF8.GetBytes($query)
 $peer = [Net.IPEndPoint]::new([ipaddress]::Any,0)
 $seen = @{}
 foreach ($round in 1,2) {
  [void]$udp.Send($bytes,$bytes.Length,'239.255.255.250',3702)
  $timer = [Diagnostics.Stopwatch]::StartNew()
  while ($timer.ElapsedMilliseconds -lt 2500) {
   try { $reply = [Text.Encoding]::UTF8.GetString($udp.Receive([ref]$peer)) }
   catch [Net.Sockets.SocketException] { if ($_.Exception.SocketErrorCode -eq 'TimedOut') { continue }; throw }
   if ($reply.Contains($id) -and $reply.Contains('ProbeMatch')) { $seen[$peer.Address.ToString()] = $true }
  }
 }
 "Respostas distintas: $($seen.Count)"
 $seen.Keys
} finally { $udp.Dispose() }
