---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-sem-programa-da-copia
commit: 749a3d4ec8c83d944d8a6377935e91e6aa77fd6c
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: `git_lido` sem programa da config da cópia (PR 1689, E1.3607, volta 3)

**Aprovado.** O A3 caiu: as quatro formas de ajudante ausente executavam o apelido da cópia em `d327d4309` e não executam no head. Os mutantes das três specs morrem no CI deste head.

**Há afrouxamento real: não.** O delta só acrescenta restrição (zera todo `alias.*` e o evento dos ganchos da config da cópia); nenhuma guarda saiu, os testes mudados ganharam a segunda camada sem perder asserção, e `tests/config.json`, `.github`, `.githooks` e `hooks` não mudaram.

- ci: 749a3d4ec8c83d944d8a6377935e91e6aa77fd6c verde

Lido nos check-runs do sha (run 51473455822 e o da catraca): concluídos com sucesso ou pulados, fora a `catraca`, que falha à espera do rótulo do dono. Não rodei a suíte inteira.

## Revalidação
Delta lido pelo `forge-check parecer delta`, a partir de `d327d4309e61f874cca6ad1d486e01194794d29c`: `bin/forge_pareceres.py`, o fragmento do changelog, `tests/test_forge_pareceres.py` e as três specs de mutantes. Depois de `749a3d4ec` a branch só recebeu pareceres de outros portões.

| Achado | Estado | Prova |
|---|---|---|
| A3, ajudante `manager.exe`, `ausente;`, `!git credential-ausente` ou por variável | Resolvido | `test_apelido_do_ajudante_de_qualquer_forma` cai em `d327d4309` e passa no head; sonda própria igual |

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Apelido da cópia não roda, seja qual for o ajudante (A3) | `test_apelido_do_ajudante_de_qualquer_forma` e sonda própria | ponto, `;`, `!git`, variável, `$(...)`, `include` | passou |
| O valor que zera o apelido não vira subcomando | `test_apelido_zerado_nao_e_subcomando` | `git-false` no PATH | passou |
| Nome com byte fora do UTF-8 também é zerado | `test_nome_com_byte_fora_do_utf8` | locale UTF-8 | passou |
| Gancho da config da cópia não roda | `test_gancho_da_config`, `test_programas_zerados_pelo_nome` | evento vazio; git 2.54 em diante | passou |
| As duas camadas protegem sozinhas | `camada("segunda")` nos testes de apelido | sem o `^alias[.]` | passou |
| Um mutante por guarda mudada morre | as três specs no CI | condições novas | passou |

O changelog agora diz que nenhum apelido `alias.*` da cópia executa, e é o que o código e a sonda mostram.

## Vermelho antes do verde
`bin/forge-testes --vermelho d327d4309e61f874cca6ad1d486e01194794d29c --modulos test_forge_pareceres`, saída 0:

```
vermelho: base=d327d4309e61 head=749a3d4ec8c8 módulos=test_forge_pareceres (restrito por --modulos)
revertidos à base: bin/forge_pareceres.py, changelog.d/v049-git-lido-sem-programa-da-copia.md, docs/qa/v049-git-lido-sem-programa-da-copia.md, docs/reviews/v049-git-lido-sem-programa-da-copia.md, docs/security/v049-git-lido-sem-programa-da-copia.md
...GitLidoSemProgramaDaCopia.test_apelido_do_ajudante_de_qualquer_forma · H=ok · B=falha · prova (asserção)
...GitLidoSemProgramaDaCopia.test_apelido_zerado_nao_e_subcomando · H=ok · B=falha · prova (asserção)
...GitLidoSemProgramaDaCopia.test_nome_com_byte_fora_do_utf8 · H=ok · B=falha · prova (asserção)
...GitLidoSemProgramaDaCopia.test_gancho_da_config · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=211; prova (asserção)=3; prova (exceção)=11
```

As 11 provas por exceção não contam aqui como prova de comportamento; as três por asserção cobrem as obrigações novas. O `test_gancho_da_config` passa na base porque o git local (2.53.0) não tem gancho por config; a guarda do gancho se prova pelo mutante no CI (git 2.56.1).

## Mutação
Logs dos três jobs `mutação (specs do diff)` do run 51473455822 (`base=ae2c6acb8d6c1dfaa068ebbed30aa18154102837`, `rev=e8d28d29b451`, o merge de `749a3d4ec` sobre a base):

| Spec | Resultado |
|---|---|
| `tests/mutantes/v049-git-lido-sem-programa-da-copia.json` | 16 de 16 `morreu` |
| `tests/mutantes/v049-git-lido-sem-programa-da-copia-2.json` | 16 de 16 `morreu`, um por erro do teste com o controle verde |
| `tests/mutantes/v049-git-lido-sem-programa-da-copia-3.json` | 1 de 1 `morreu` |

Nenhum sobrevivente e nenhum sem veredito. `bin/forge-mutante --cobertura --base d327d4309e61f874cca6ad1d486e01194794d29c` saiu 0.

## Sonda própria
Sobre o servidor local 401 da classe de teste, com HOME, remoto e cópia temporários; `ls-remote`, `fetch`, `lista_fechada` e `credential fill`. A isca só cria um arquivo.

| `credential.helper` global | Em `d327d4309` | No head |
|---|---|---|
| `manager.exe`, `ausente;`, `!git credential-ausente`, `$NOMEAJ`, `$(echo xyz)` | a isca rodou | não rodou |
| `!git credential-manager.exe get` | a isca rodou | não rodou |
| `inc;` (apelido num arquivo incluído), `Ausente;` | a isca rodou | não rodou |

## O que não verifiquei
- Sonda e vermelho só no git 2.53.0. O gancho da config não foi exercitado localmente.
- Apelido em `config.worktree`: o head o lista, mas o controle na base não executou, então a sonda não prova nada sobre ele.
- Com 60 mil apelidos na cópia, o head devolve `(128, "")` e a base lia: a linha de comando estoura e a leitura falha fechada, sem executar nada. Só quem já escreve na cópia faz isso; não abri defeito.
- Acessibilidade e E2E de tela: não se aplicam.
