---
tipo: qa
contrato: 1
pedido: release-0.51.3
branch: melhoria/release-0.51.3
commit: 68f00fdcf5cc26dc48aef797b5ad97fe06c5e39c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-30
---
# QA: release-0.51.3

Leva dos 27 PRs da 0.51.3 julgada em conjunto, `34e4738024341f094a1da0c98208dae54402b073..68f00fdcf5cc26dc48aef797b5ad97fe06c5e39c` (PR 2001). Cada PR tem parecer próprio; aqui se conferiu como eles se juntam e o que muda para quem atualiza.

- ci: 68f00fdcf5cc26dc48aef797b5ad97fe06c5e39c verde

Lido no run 52743009079 deste head: as 10 partes da suíte, o teto de pulados, a instalação, as verificações longas, a mutação do diff e a catraca.

## Achados

- A1 (recomendado) CHANGELOG.md:42 · o resumo do `forge atualizar` corta a entrada na 1.ª frase e não mostra o que fazer quem tinha a chave só na cópia; a mensagem da busca da develop, na execução seguinte, diz. Visto no ensaio de 0.51.2 para 0.51.3.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 projeto novo neste head | CT-01 | pasta vazia | passou |
| CA-2 atualização da 0.51.2 | CT-02 | árvores reais das duas versões | passou |
| CA-3 volta à 0.51.2 | CT-03 | atualização não mesclada | passou |
| CA-4 cópia e fechamento juntos (1980, 1981, 1984, 1990, 1991, 1992, 1996) | CT-04, CT-05 | cópia da 0.51.2 sob o hook da 0.51.3 | passou |
| CA-5 o que falta a quem atualiza (1994) | CT-06 | chave só na cópia, `git://`, `insteadOf` | passou, com o A1 |
| CA-6 pareceres da leva | CT-07 | 81 arquivos | passou |
| CA-7 afrouxamento da versão | CT-08 | arquivo protegido | nenhum |

## Cenários e resultado real

Tudo em casa, projeto e remoto descartáveis, sem rede real e sem tocar a instalação real. O `claude` das atualizações é o falso de `tests/test_atualizar.py`, e a bancada é a dele, com as árvores reais das duas versões publicadas num remoto local.

- **CT-01, projeto novo:** `forge-init` do head cria 39 arquivos e grava `0.51.3`; `forge-check docs` sai 0. O `forge-doutor` sai 1 só com avisos do ambiente descartável (sem GitHub, sem sandbox, sem `develop` e `homolog`).
- **CT-02, atualização:** `forge atualizar --sim` rodado pela 0.51.2 sai 0, cria `forge/upgrade-0.51.3`, muda só `.forge/versao` e deixa a árvore limpa. O doutor da 0.51.3 aponta só a proteção de branches, que não se confere sem GitHub.
- **CT-03, volta:** `forge voltar-versao` da 0.51.3 sai 0, volta para `main` no mesmo commit de antes, com `.forge/versao` em `0.51.2`, árvore limpa e o plugin fixado em `v0.51.2`.
- **CT-04, cópias:** `clone` da 0.51.2 e da 0.51.3, e `worktree` da 0.51.3, passam pela conferência de objetos do hook `agentes`; um `clone --shared`, que lê objetos de outra pasta, é recusado. O nome fora da forma ganha o aviso com um nome que serve. `varrer --seco` não solta cópia de uso recente; `--seco --enviadas` sem `gh` utilizável recusa e nada apaga.
- **CT-05, fechamento:** 1981, 1991 e 1996 mexem no mesmo `bin/forge-fechar`; o conjunto foi provado pela suíte do CI neste head, não por ensaio local de merge real.
- **CT-06, chave só na cópia:** com `core.sshCommand` só na config da cópia, a 0.51.2 busca a `develop` e a 0.51.3 não busca, diz a chave (`core.sshcommand`) e o que fazer, e segue com a que está na cópia. Com a chave na config global, busca. `git://` e `url.*.insteadOf` da cópia também recusam com a correção; caminho local e `file://` seguem.
- **CT-07, pareceres:** 27 de review, 27 de QA e 27 de segurança, todos `aprovado` e com `contrato: 1`, sem bug crítico, alto ou médio; `docs/security/aceites/` não muda. O `scripts/promover-homolog.py --dry-run` do head lê os 81 sem recusa (a `develop` ainda em 0.51.2, sem a marca).
- **CT-08, afrouxamento:** os 81 arquivos foram lidos pela linha ou pela seção de afrouxamento; nenhum diz que há.

## Regras afrouxadas na versão

afrouxamento real: não. Nenhum PR da leva tira recusa nem dá permissão, pelos três pareceres de cada um; a marca em si só mexe em versão, CHANGELOG e fragmentos. O rótulo `afrouxa-regra` é pedido porque há arquivo protegido mudado.

| PR | Arquivo protegido | Regra afrouxada |
|---|---|---|
| #1967, #1968, #1969 | nenhum (só o rótulo) | nenhuma |
| #1975 | `bin/forge-check` | nenhuma |
| #1978 | `bin/forge-check` | nenhuma |
| #1979 | `hooks/conformidade.py` | nenhuma (só aperta) |
| #1983 | `tests/catraca.py` | nenhuma (só texto) |
| #1985 | `hooks/_comum.py` | nenhuma |
| #1986 | `hooks/parecer.py`, `bin/forge_pareceres.py` | nenhuma |
| #1989 | `bin/forge-mutante` | nenhuma |

## O que avisar a quem atualiza
- Quem tem a chave, a credencial ou o proxy só na config da cópia grava na config global (`git config --global`, com `includeIf` para uma pasta).
- `origin` com `git://` ou ajudante próprio passa a https ou ssh.
- `forge-fechar` pede git 2.39 ou mais novo; antes do 2.38 o passo 2b já parava.
- Cópia que lê objetos do git de outra pasta se renomeia e se recria com `forge-copia clone`.
- Sem migração nova: no projeto, a atualização muda só `.forge/versao`.

## Limites
- Sem suíte nem mutação locais, por pedido do brief; valem as do CI. Nenhum teste novo, então não há vermelho antes do verde a colar.
- Sem merge real pelo `forge-fechar`, sem `gh` contra repositório descartável e sem base de objetos `https`.
- Carga do cgroup não lida (sem `cpu.pressure`); não houve medida de velocidade.
