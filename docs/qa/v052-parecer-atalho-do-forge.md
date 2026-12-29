---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-parecer-atalho-do-forge
commit: ab855d0200bfb5898d3a892903dc1799d0d7e323
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v052, o atalho do resultado gravado vale só no Forge (E900.563, PR 1923)

Aprovado. No diff, o aprovado gravado só dispensa a conferência no `gh pr ready` e no `gh pr merge` quando a cópia, a sessão e o destino lido do comando e dos remotos são do Forge.

- ci: ab855d0200bfb5898d3a892903dc1799d0d7e323 verde

CI lido uma vez por `gh pr checks 1923`: concluídos e verdes ou pulados; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. Os nove jobs de `mutação (specs do diff)` passaram.

afrouxamento real: não. A liberação pelo aprovado gravado pedia clone do Forge; agora pede o mesmo clone e mais área, sessão, destino e commits sem `.forge/versao`, um subconjunto do que liberava antes. A recusa pelo reprovado e a exigência do `gh pr create` não mudam. A mudança no `slug` só corta consulta e fragmento da URL e não abre caminho sem conferência. Nos testes antigos as asserções são as mesmas; mudou o ambiente (casa e área fictícias).

## Critério → teste → resultado
Testes de `tests/test_parecer_atalho_do_forge.py`, salvo indicação.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cópia do Forge na área | `test_clone_fora_da_area_refaz`, `test_subpasta_da_area_refaz`, `test_area_por_link_libera` | só filho direto, pelo caminho real | passou |
| Sessão do Forge | `test_sessao_que_nao_e_do_forge_refaz` | projeto, pasta solta, subpasta, não declarada | passou |
| Destino do Forge | classe `Destino` | outro repositório, sem remoto, comando que o hook não lê | passou |
| Projeto segue conferido | `test_projeto_na_area_refaz`, classe `VersaoNoGit` | `.forge/versao` no disco, no commit ou na base; git que falha | passou |
| Forge segue com o atalho | classe `NoForge` | https, ssh, `-R`, `GH_REPO=`, URL | passou |
| Testes novos caem sem cada condição | specs `tests/mutantes/v052-parecer-atalho-do-forge*.json` | uma condição por mutante | verdes no CI |
| Prazo vencido dá saída | `test_prazo_vencido_*` e roteiro abaixo | Forge e projeto | passou |

## Cenários e resultado real

### Módulo do diff
`python3 -m unittest tests.test_parecer_atalho_do_forge`: 27 testes, OK. A suíte é a do CI.

### Vermelho antes do verde
`bin/forge-testes --vermelho 1080c5980647d9f0563d78258cd94696ee9f39fa --modulos test_parecer_atalho_do_forge`:

```
vermelho: base=1080c5980647 head=ab855d0200bf módulos=test_parecer_atalho_do_forge (restrito por --modulos)
revertidos à base: changelog.d/v052-parecer-atalho-do-forge.md, docs/hooks.md, hooks/parecer.py
contagem: não prova (passa na base)=7; prova (asserção)=20
```

Os 7 que passam na base guardam o que não devia mudar (liberação no Forge, reprovado, `gh pr create`, projeto).

### Mutantes
Pelo brief, a mutação é a do CI. Localmente, `bin/forge-mutante --cobertura --base 1080c5980647d9f0563d78258cd94696ee9f39fa` lista cada condição mudada de `hooks/parecer.py` como coberta por mutante declarado, com uma isenção da linha antiga, substituída por uma mais estrita.

### Prazo vencido, seguindo o "Corrigir" em pastas temporárias
Conferência tornada lenta para vencer o prazo; depois, o comando sugerido executado de verdade.

| Onde | Passo | Resultado |
|---|---|---|
| Forge, clone fora da área | recusa manda rodar o `gh` de um clone na área | rc 2 |
| Forge, clone na área, sem resultado | recusa manda rodar `forge-check pr p1 --ref feature/x --base develop` | rc 2 |
| Forge, comando sugerido | grava o aprovado | rc 0 |
| Forge, hook em seguida | libera só lendo | rc 0 |
| Projeto, merge | recusa manda rodar o mesmo comando | rc 2 |
| Projeto, comando sugerido e hook com a conferência sem lentidão | aprovado | rc 0 |

O comando sugerido pede o que o `forge-check pr` sempre pede (conferência da entrega no pedido; no Forge, a prova de CI ou de suíte no parecer): o projeto e o clone fictícios ganharam essas linhas. No projeto, o aprovado gravado não substitui a conferência, como antes do diff.
