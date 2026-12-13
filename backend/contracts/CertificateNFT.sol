// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/token/ERC721/extensions/ERC721URIStorage.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract CertificateNFT is ERC721, ERC721URIStorage, Ownable {
    uint256 private _tokenIds;
    
    struct Certificate {
        string subject;
        string studentName;
        uint256 score;
        uint256 timestamp;
        bool verified;
    }
    
    mapping(uint256 => Certificate) public certificates;
    mapping(address => uint256[]) public userCertificates;
    // Prevents minting the same subject twice to the same student
    mapping(address => mapping(bytes32 => bool)) private _hasSubjectCertificate;

    uint256 public constant MAX_SCORE = 100;
    uint256 public constant MAX_SUBJECT_LENGTH = 64;
    uint256 public constant MAX_NAME_LENGTH = 128;
    uint256 public constant MAX_URI_LENGTH = 512;
    
    event CertificateMinted(
        uint256 indexed tokenId,
        address indexed student,
        string subject,
        uint256 score,
        string tokenURI
    );
    
    event CertificateRevoked(uint256 indexed tokenId);

    constructor() ERC721("OpenLearnX Certificate", "OLXC") {}

    /// @notice Mark a certificate as no longer valid; verifyCertificate then returns false.
    function revokeCertificate(uint256 tokenId) public onlyOwner {
        require(_ownerOf(tokenId) != address(0), "Certificate does not exist");
        require(certificates[tokenId].verified, "Certificate already revoked");
        certificates[tokenId].verified = false;
        emit CertificateRevoked(tokenId);
    }
    
    /// @notice Mint a certificate without result data. No subject or score is recorded
    ///         (they stay empty/zero) so the contract never invents a result; use
    ///         mintCertificateWithDetails when the subject and score are known.
    function mintCertificate(
        address to,
        string memory _tokenURI
    ) public onlyOwner returns (uint256) {
        uint256 newTokenId = ++_tokenIds;
        
        _mint(to, newTokenId);
        _setTokenURI(newTokenId, _tokenURI);
        
        certificates[newTokenId] = Certificate({
            subject: "",
            studentName: "",
            score: 0,
            timestamp: block.timestamp,
            verified: true
        });
        
        userCertificates[to].push(newTokenId);
        
        emit CertificateMinted(newTokenId, to, "", 0, _tokenURI);
        
        return newTokenId;
    }
    
    function mintCertificateWithDetails(
        address to,
        string memory _tokenURI,
        string memory subject,
        string memory studentName,
        uint256 score
    ) public onlyOwner returns (uint256) {
        require(score <= MAX_SCORE, "Score must be 0-100");
        require(bytes(subject).length > 0, "Subject required");
        require(bytes(subject).length <= MAX_SUBJECT_LENGTH, "Subject too long");
        require(bytes(studentName).length <= MAX_NAME_LENGTH, "Student name too long");
        require(bytes(_tokenURI).length <= MAX_URI_LENGTH, "Token URI too long");
        bytes32 subjectKey = keccak256(bytes(subject));
        require(!_hasSubjectCertificate[to][subjectKey], "Certificate already issued for subject");
        _hasSubjectCertificate[to][subjectKey] = true;

        uint256 newTokenId = ++_tokenIds;
        
        _mint(to, newTokenId);
        _setTokenURI(newTokenId, _tokenURI);
        
        certificates[newTokenId] = Certificate({
            subject: subject,
            studentName: studentName,
            score: score,
            timestamp: block.timestamp,
            verified: true
        });
        
        userCertificates[to].push(newTokenId);
        
        emit CertificateMinted(newTokenId, to, subject, score, _tokenURI);
        
        return newTokenId;
    }
    
    function getCertificate(uint256 tokenId) 
        public 
        view 
        returns (Certificate memory) 
    {
        require(_ownerOf(tokenId) != address(0), "Certificate does not exist");
        return certificates[tokenId];
    }
    
    function getUserCertificates(address user) 
        public 
        view 
        returns (uint256[] memory) 
    {
        return userCertificates[user];
    }
    
    function verifyCertificate(uint256 tokenId) 
        public 
        view 
        returns (bool) 
    {
        require(_ownerOf(tokenId) != address(0), "Certificate does not exist");
        return certificates[tokenId].verified;
    }
    
    function totalSupply() public view returns (uint256) {
        return _tokenIds;
    }
    
    /// @dev Certificates attest to the original recipient and cannot be transferred.
    function _beforeTokenTransfer(address from, address to, uint256 firstTokenId, uint256 batchSize)
        internal
        override
    {
        require(from == address(0) || to == address(0), "Certificates cannot be transferred");
        super._beforeTokenTransfer(from, to, firstTokenId, batchSize);
    }

    // Override required functions
    function _burn(uint256 tokenId) 
        internal 
        override(ERC721, ERC721URIStorage) 
    {
        super._burn(tokenId);
    }
    
    function tokenURI(uint256 tokenId)
        public
        view
        override(ERC721, ERC721URIStorage)
        returns (string memory)
    {
        return super.tokenURI(tokenId);
    }
    
    function supportsInterface(bytes4 interfaceId)
        public
        view
        override(ERC721, ERC721URIStorage)
        returns (bool)
    {
        return super.supportsInterface(interfaceId);
    }
}