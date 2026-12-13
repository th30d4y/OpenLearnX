// SPDX-License-Identifier: GPL-3.0

pragma solidity ^0.8.0;

contract Messenger {
    // `timestamp` is the client-supplied display string; `blockTimestamp` is the
    // trustworthy time recorded by the chain and should be used for ordering/audit.
    event message(
        address indexed from,
        string message,
        address to,
        string timestamp,
        uint256 blockTimestamp
    );

    function sendMessage(address _to, string memory _message, string memory time) public {
        emit message(msg.sender, _message, _to, time, block.timestamp);
    }
}
