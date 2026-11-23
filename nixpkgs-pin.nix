# instantané fixe de nixpkgs : tête de la branche nixos-26.05 le 5 novembre 2026
let
  rev = "c56a87d8e41ce69bd2af57eb35dcc117a9dfca33";
  sha256 = "06g8y8y9bysnpxrl6bfqmn63l8w2lx2yhj0618r34j5jfqy5vjpx";
in
import (builtins.fetchTarball {
  url = "https://github.com/NixOS/nixpkgs/archive/${rev}.tar.gz";
  inherit sha256;
})
