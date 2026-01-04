// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract TicketNFT {
    uint256 public nextTokenId = 1;
    address public admin;

    struct TicketInfo {
        uint256 eventId;
    }

    mapping(uint256 => TicketInfo) public ticketData;

    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin can perform this action");
        _;
    }

    constructor() {
        admin = msg.sender;
    }

    function mintTickets(uint256 eventId, uint256 quantity)
        external
        onlyAdmin
        returns (uint256[] memory)
    {
        uint256[] memory mintedTokens = new uint256[](quantity);

        for (uint256 i = 0; i < quantity; i++) {
            ticketData[nextTokenId] = TicketInfo(eventId);
            mintedTokens[i] = nextTokenId;
            nextTokenId++;
        }

        return mintedTokens;
    }
}
