$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)

$supportedProtocolVersions = @(
    '2025-11-25',
    '2025-06-18',
    '2025-03-26',
    '2024-11-05'
)
$toolDescription = @{
    name = 'echo'
    description = 'Return the supplied message unchanged.'
    inputSchema = @{
        type = 'object'
        properties = @{
            message = @{
                type = 'string'
                description = 'The message to echo.'
            }
        }
        required = @('message')
        additionalProperties = $false
    }
}
$multiplyToolDescription = @{
    name = 'multiply'
    description = 'Multiply two numbers.'
    inputSchema = @{
        type = 'object'
        properties = @{
            a = @{
                type = 'number'
                description = 'The first factor.'
            }
            b = @{
                type = 'number'
                description = 'The second factor.'
            }
        }
        required = @('a', 'b')
        additionalProperties = $false
    }
}
$availableTools = @($toolDescription, $multiplyToolDescription)

function Send-JsonRpcMessage {
    param([hashtable]$Message)

    $json = ConvertTo-Json -InputObject $Message -Depth 20 -Compress
    [Console]::Out.WriteLine($json)
}

function Send-JsonRpcError {
    param(
        [AllowNull()][object]$Id,
        [int]$Code,
        [string]$Message
    )

    Send-JsonRpcMessage @{
        jsonrpc = '2.0'
        id = $Id
        error = @{
            code = $Code
            message = $Message
        }
    }
}

while ($null -ne ($line = [Console]::In.ReadLine())) {
    if ([string]::IsNullOrWhiteSpace($line)) {
        continue
    }

    try {
        $request = ConvertFrom-Json -InputObject $line -ErrorAction Stop
    }
    catch {
        Send-JsonRpcError -Id $null -Code -32700 -Message 'Parse error'
        continue
    }

    if ($null -eq $request.method) {
        continue
    }

    $hasId = $null -ne $request.PSObject.Properties['id']
    $requestId = $null
    if ($hasId) {
        $requestId = $request.id
    }
    $params = $request.params

    switch ($request.method) {
        'initialize' {
            if (-not $hasId) {
                continue
            }
            $requestedVersion = $params.protocolVersion
            if ($supportedProtocolVersions -contains $requestedVersion) {
                $protocolVersion = $requestedVersion
            }
            else {
                $protocolVersion = $supportedProtocolVersions[0]
            }
            Send-JsonRpcMessage @{
                jsonrpc = '2.0'
                id = $requestId
                result = @{
                    protocolVersion = $protocolVersion
                    capabilities = @{
                        tools = @{
                            listChanged = $false
                        }
                    }
                    serverInfo = @{
                        name = 'echo-windows'
                        version = '1.0.0'
                    }
                }
            }
        }
        'notifications/initialized' {
            continue
        }
        'notifications/cancelled' {
            continue
        }
        'ping' {
            if ($hasId) {
                Send-JsonRpcMessage @{
                    jsonrpc = '2.0'
                    id = $requestId
                    result = @{}
                }
            }
        }
        'tools/list' {
            if ($hasId) {
                Send-JsonRpcMessage @{
                    jsonrpc = '2.0'
                    id = $requestId
                    result = @{
                        tools = $availableTools
                    }
                }
            }
        }
        'tools/call' {
            if (-not $hasId) {
                continue
            }
            if ($params.name -eq 'echo') {
                $message = $params.arguments.message
                if ($message -isnot [string]) {
                    Send-JsonRpcMessage @{
                        jsonrpc = '2.0'
                        id = $requestId
                        result = @{
                            isError = $true
                            content = @(
                                @{
                                    type = 'text'
                                    text = 'The message argument must be a string.'
                                }
                            )
                        }
                    }
                    continue
                }
                Send-JsonRpcMessage @{
                    jsonrpc = '2.0'
                    id = $requestId
                    result = @{
                        content = @(
                            @{
                                type = 'text'
                                text = $message
                            }
                        )
                    }
                }
            }
            elseif ($params.name -eq 'multiply') {
                $arguments = $params.arguments
                $a = $arguments.a
                $b = $arguments.b
                $numericTypes = @(
                    [byte], [sbyte], [int16], [uint16], [int], [uint32],
                    [long], [uint64], [single], [double], [decimal]
                )
                $aIsNumber = $false
                $bIsNumber = $false
                foreach ($numericType in $numericTypes) {
                    if ($a -is $numericType) {
                        $aIsNumber = $true
                    }
                    if ($b -is $numericType) {
                        $bIsNumber = $true
                    }
                }
                if (-not $aIsNumber -or -not $bIsNumber) {
                    $toolResult = @{
                        isError = $true
                        content = @(
                            @{
                                type = 'text'
                                text = 'Arguments a and b must both be numbers.'
                            }
                        )
                    }
                }
                else {
                    $product = [double]$a * [double]$b
                    if ([double]::IsNaN($product) -or [double]::IsInfinity($product)) {
                        $toolResult = @{
                            isError = $true
                            content = @(
                                @{
                                    type = 'text'
                                    text = 'The product is outside the supported numeric range.'
                                }
                            )
                        }
                    }
                    else {
                        $formattedProduct = $product.ToString(
                            'R',
                            [Globalization.CultureInfo]::InvariantCulture
                        )
                        $toolResult = @{
                            content = @(
                                @{
                                    type = 'text'
                                    text = $formattedProduct
                                }
                            )
                        }
                    }
                }
                Send-JsonRpcMessage @{
                    jsonrpc = '2.0'
                    id = $requestId
                    result = $toolResult
                }
            }
            else {
                Send-JsonRpcMessage @{
                    jsonrpc = '2.0'
                    id = $requestId
                    result = @{
                        isError = $true
                        content = @(
                            @{
                                type = 'text'
                                text = 'Unknown tool.'
                            }
                        )
                    }
                }
            }
        }
        default {
            if ($hasId) {
                Send-JsonRpcError -Id $requestId -Code -32601 -Message 'Method not found'
            }
        }
    }
}
