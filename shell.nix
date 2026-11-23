# environnement nix épinglé : python 3.14.8 + numpy 2.4.4, gcc 16.2.0, rustc 1.95.0, go 1.26.10
let
  pkgs = import ./nixpkgs-pin.nix {};
in
# gcc16Stdenv pour avoir gcc 16 comme sur fedora (sinon gcc 15 par défaut)
(pkgs.mkShell.override { stdenv = pkgs.gcc16Stdenv; }) {
  packages = [
    (pkgs.python314.withPackages (ps: [ ps.numpy ]))
    pkgs.rustc
    pkgs.go
  ];
}
