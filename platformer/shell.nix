{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  packages = [
    (pkgs.python3.withPackages (python-pkgs: [
      python-pkgs.pygame
    ]))
  ];

  shellHook = ''
    export SDL_VIDEODRIVER=x11
    echo "Pygame chargé !"
  '';
}

