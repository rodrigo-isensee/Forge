---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-sem-programa-da-copia
commit: 5ef35c1fddc3a07a9d6923d910a9258eb513fe55
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: `git_lido` sem programa da config da cópia (PR 1689, E1.3647, voltas 4 e 5)

**Aprovado.** Os três testes novos das voltas 4 e 5 caem no código anterior e passam no head, e os mutantes das quatro specs morrem no CI deste head.

**Há afrouxamento real: não.** O delta passa os nomes lidos ao git em bytes, sem decodificar. Nenhuma guarda saiu, os testes mudados mantêm a comparação exata dos nomes e valores (agora em bytes), e `tests/config.json`, `.github`, `.githooks` e `hooks` não mudaram.

- ci: 5ef35c1fddc3a07a9d6923d910a9258eb513fe55 verde

Lido no `gh pr checks 1689` (run 51490523835): concluídos com sucesso ou pulados, fora `bateria`, `bateria (pareceres)` e `catraca`, que esperam este parecer e o rótulo. Não rodei a suíte inteira.

## Revalidação
Delta lido pelo `forge-check parecer delta`, a partir de `749a3d4ec8c83d944d8a6377935e91e6aa77fd6c`: `bin/forge_pareceres.py`, o fragmento do changelog, `tests/test_forge_pareceres.py` e duas specs de mutantes.

O meu parecer anterior aprovou `749a3d4ec` testando o nome fora do UTF-8 só em locale UTF-8. O caso do locale de outra codificação foi achado por outros portões e agora tem teste.

| Obrigação (E1.3504) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nome com acento é zerado num locale que não é UTF-8 | `test_nome_com_acento_fora_do_utf8` | ISO-8859-1, nome que não cabe na codificação | passou |
| Apelido com acento não roda nas três leituras | `test_apelido_com_acento_fora_do_utf8` | `ls-remote`, `fetch`, `lista_fechada` | passou |
| O nome volta ao git com os mesmos bytes | `test_nome_sai_com_os_mesmos_bytes` | BIG5, em que decodificar e codificar troca bytes | passou |
| Os testes que já existiam seguem valendo com nomes em bytes | `test_programas_zerados_pelo_nome`, `test_nome_com_byte_fora_do_utf8` | apelido e evento | passou (CI) |

O fragmento do changelog diz o que o código e os testes mostram.

## Sem pulo no CI
`tests/test_forge_pareceres.py` rodou na parte 10/10 da suíte (Python 3.12): 1803 testes, `OK`, nenhum pulado. O único pulado das dez partes está na 5/10, que não roda esse módulo. Os testes novos criam o próprio locale pelo `localedef` e conferem a codificação do processo filho, então falham, e não pulam, se o locale faltar.

## Vermelho antes do verde
`bin/forge-testes --vermelho <base> --modulos test_forge_pareceres`, saída 0 nas duas bases:

```
vermelho: base=749a3d4ec8c8 head=5ef35c1fddc3 módulos=test_forge_pareceres (restrito por --modulos)
revertidos à base: bin/forge_pareceres.py, changelog.d/v049-git-lido-sem-programa-da-copia.md, docs/qa/v049-git-lido-sem-programa-da-copia.md, docs/reviews/v049-git-lido-sem-programa-da-copia.md, docs/security/v049-git-lido-sem-programa-da-copia.md
mantidos no HEAD: tests/mutantes/v049-git-lido-sem-programa-da-copia-3.json, tests/mutantes/v049-git-sem-filtros-neutro.json, tests/test_forge_pareceres.py
...GitLidoSemProgramaDaCopia.test_apelido_com_acento_fora_do_utf8 · H=ok · B=falha · prova (asserção)
...GitLidoSemProgramaDaCopia.test_nome_com_acento_fora_do_utf8 · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=226; prova (asserção)=2

vermelho: base=0a20ad882d54 head=5ef35c1fddc3 módulos=test_forge_pareceres (restrito por --modulos)
revertidos à base: bin/forge_pareceres.py, changelog.d/v049-git-lido-sem-programa-da-copia.md, docs/reviews/v049-git-lido-sem-programa-da-copia.md, docs/security/v049-git-lido-sem-programa-da-copia.md
mantidos no HEAD: tests/mutantes/v049-git-lido-sem-programa-da-copia-3.json, tests/mutantes/v049-git-sem-filtros-neutro.json, tests/test_forge_pareceres.py
...GitLidoSemProgramaDaCopia.test_nome_sai_com_os_mesmos_bytes · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=227; prova (asserção)=1
```

A primeira base prova os dois testes da volta 4; a segunda, o da volta 5.

## Mutação
Logs dos quatro jobs `mutação (specs do diff)` do run 51490523835 (`base=8eb3ce531f9901ec6368f898427d2dd02829c8f7`, `rev=a3ec9acbf608633976336012e20d34e665edf000`):

| Spec | Resultado |
|---|---|
| `tests/mutantes/v049-git-lido-sem-programa-da-copia.json` | 16 de 16 `morreu` |
| `tests/mutantes/v049-git-lido-sem-programa-da-copia-2.json` | 16 de 16 `morreu`, um por erro do teste com o controle verde |
| `tests/mutantes/v049-git-lido-sem-programa-da-copia-3.json` | 3 de 3 `morreu`, inclusive os dois novos (nomes sem decodificação) |
| `tests/mutantes/v049-git-sem-filtros-neutro.json` | 6 de 6 `morreu` |

Nenhum sobrevivente e nenhum sem veredito. `bin/forge-mutante --cobertura --base 749a3d4ec8c83d944d8a6377935e91e6aa77fd6c` saiu 0; a linha do filtro de nome vazio, que a ferramenta não lista, tem mutante na spec neutra.

## Sonda própria
`git_lido` sobre cópia temporária, com `LC_ALL=C` e `C.UTF-8`: apelidos com acento, com byte solto, com espaço e com `=` no nome e um gancho com travessão saem com os bytes da config, e a leitura responde 0.

## O que não verifiquei
- Vermelho e sonda só no git 2.53.0 e no Python 3.14; o CI cobre o 3.12. O gancho da config não foi executado localmente.
- A sonda confere os bytes passados ao git, não a execução de um apelido; essa é a dos testes.
- Acessibilidade e E2E de tela: não se aplicam.
