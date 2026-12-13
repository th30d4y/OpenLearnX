// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

import "../contracts/CertificateNFT.sol";

contract CertificateNFTTest {
    CertificateNFT private certificate;

    function setUp() public {
        certificate = new CertificateNFT();
    }

    function testDetailedMintPersistsAndIndexesMetadata() public {
        uint256 id = certificate.mintCertificateWithDetails(
            address(this), "ipfs://certificate", "Programming", "Example student", 92
        );
        CertificateNFT.Certificate memory details = certificate.getCertificate(id);
        require(details.score == 92, "score");
        require(keccak256(bytes(details.subject)) == keccak256("Programming"), "subject");
        require(certificate.verifyCertificate(id), "verification");
        require(certificate.ownerOf(id) == address(this), "owner");
        uint256[] memory issued = certificate.getUserCertificates(address(this));
        require(issued.length == 1 && issued[0] == id, "recipient index");
    }

    function testRevokedCertificateDoesNotVerify() public {
        uint256 id = certificate.mintCertificateWithDetails(
            address(this), "ipfs://certificate", "Programming", "Example student", 92
        );
        certificate.revokeCertificate(id);
        require(!certificate.verifyCertificate(id), "revoked certificate verified");
    }

    function testRejectsDuplicateSubjectForRecipient() public {
        certificate.mintCertificateWithDetails(
            address(this), "ipfs://certificate", "Programming", "Example student", 92
        );
        try certificate.mintCertificateWithDetails(
            address(this), "ipfs://duplicate", "Programming", "Example student", 88
        ) returns (uint256) {
            revert("duplicate accepted");
        } catch {}
    }
}
