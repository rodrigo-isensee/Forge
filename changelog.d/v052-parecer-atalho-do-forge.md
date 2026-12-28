### Alterado
- O hook parecer só usa o resultado gravado como atalho no gh pr ready e no gh pr merge quando a cópia, a sessão e o repositório de destino são do Forge. Nos outros casos, refaz a conferência. Para manter o atalho: clone em ~/.forge-contrib/wt/, sessão do Forge e o gh pr sozinho na chamada, só com o cd antes (v052 E900.563)
