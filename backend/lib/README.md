# Vendored libraries

## openzeppelin-contracts

A copy of [OpenZeppelin Contracts](https://github.com/OpenZeppelin/openzeppelin-contracts)
**v4.9.0** is committed directly in `openzeppelin-contracts/` (it is not a git submodule).
`backend/foundry.toml` remaps `@openzeppelin/` to this directory.

To upgrade, replace the directory with the files of the new release tag and update the
version above. The imports in `backend/contracts/` must be checked against the new major or
minor version, since the API changes between 4.x and 5.x.
