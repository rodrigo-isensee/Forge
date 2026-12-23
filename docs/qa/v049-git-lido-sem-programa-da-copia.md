---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-sem-programa-da-copia
commit: d327d4309e61f874cca6ad1d486e01194794d29c
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: `git_lido` sem programa da config da cópia (PR 1689, E1.3589, voltas 1 e 2)

**Reprovado**, por um bloqueante. O A1 e o A2 da rodada anterior estão resolvidos, os testes novos caem sem o conserto e os mutantes das duas specs morrem. Mas o A5 da segurança fechou só em parte: reproduzi no head quatro formas de ajudante ausente que ainda executam o apelido da cópia.

**Há afrouxamento real: não.** O delta só acrescenta restrição; nenhuma guarda saiu, nenhum teste perdeu asserção e `tests/config.json` não mudou.

- ci: d327d4309e61f874cca6ad1d486e01194794d29c verde

Lido nos check-runs do sha (run 51461750112 e o da catraca): concluídos com sucesso ou pulados; a `catraca` espera o rótulo do dono. Não rodei a suíte inteira.

## Achados
- A3 (bloqueante) bin/forge_pareceres.py:380 · ajudante global ausente `manager.exe`, `ausente;`, `!git credential-ausente` ou por variável do shell ainda executa o apelido `credential-<nome>` da cópia no `ls-remote`, no `fetch` e na `lista_fechada`; o changelog diz que não executa. Sem teste das quatro formas

## Revalidação
Delta lido pelo `forge-check parecer delta`, a partir de `0200078bc868b7e1f9d37019f620f154bab58d2b`: `bin/forge_pareceres.py`, o fragmento do changelog, `tests/test_forge_pareceres.py` e a spec nova de mutantes. Depois de `d327d4309` a branch só recebeu pareceres de outros portões.

| Achado | Estado | Prova |
|---|---|---|
| A1, apelido `remote-<nome>` de transporte liberado | Resolvido | 5 testes caem em `0200078bc` e passam no head |
| A2, `SSH_ASKPASS` do ambiente | Resolvido | declarado no fragmento do changelog |
| A5 da segurança, apelido `credential-<nome>` | Parcial | 5 testes caem em `53f69a646` e passam no head; as quatro formas do A3 seguem abertas |

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Apelido de transporte liberado não roda | 5 testes de `GitLidoSemProgramaDaCopia` | `file`, `ssh`, `https`, `none`, apelido em cadeia | passou |
| Apelido de ajudante ausente não roda | 5 testes da mesma classe | nome simples, com argumento, aspas, URL, sublinhado | passou |
| Nenhum programa da config da cópia na rede | sonda própria | ponto no nome, `;`, `!git`, variável | **falhou** (A3) |
| Ajudante legítimo do usuário responde | `test_ajudante_do_usuario_segue` | instalado, `store`, forma com `!` | passou |
| Um mutante por guarda mudada morre | as duas specs no CI | cada guarda nova | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho <base> --modulos test_forge_pareceres`, com `head=d327d4309e61`, saída 0 nas duas bases. Os testes abaixo saem `H=ok · B=falha · prova (asserção)`; nenhum teste cai no head.

- `base=0200078bc868` (antes da volta 1): `apelido_do_transporte_file`, `_ssh`, `_https`, `_none`, `apelido_em_cadeia`, `apelido_do_ajudante_ausente`, `apelido_do_ajudante_de_nome_parecido`, `apelido_do_ajudante_em_cadeia`, `apelido_do_ajudante_so_na_forma_antiga` e `apelidos_zerados_por_ajudante`.
- `base=53f69a646735` (antes da volta 2): os quatro de `apelido_do_ajudante` e `apelidos_zerados_por_ajudante`.

O servidor que responde 401 é só local: escuta em `127.0.0.1`, em porta efêmera, com certificado autoassinado gerado na pasta temporária do teste, e é encerrado no fim.

## Mutação
Logs dos dois jobs `mutação (specs do diff)` do run 51461750112 (`base=4c43bcb896d7721c6fa17e0687933ba90fe8581a`, `rev=e17536b0820d`): `tests/mutantes/v049-git-lido-sem-programa-da-copia.json` com 14 de 14 `morreu` e `tests/mutantes/v049-git-lido-sem-programa-da-copia-2.json` com 14 de 14 `morreu`, um deles por erro do teste com o controle verde (a aspa aberta no ajudante). Nenhum sobrevivente e nenhum sem veredito.

`bin/forge-mutante --cobertura --base 0200078bc868b7e1f9d37019f620f154bab58d2b` saiu 0. A cobertura vale para as guardas escritas, não para a que falta (A3).

## Cenários e resultado real

### A3
Passos, sobre o servidor local 401 do próprio teste, com HOME e repositórios temporários: a config global com um só `credential.helper`, a cópia com `alias.credential-<apelido>` e a forma `.command` apontando para uma isca que só cria um arquivo, e as três leituras. Esperado: a isca não roda.

| `credential.helper` global | Apelido da cópia | Obtido no head, nas três leituras |
|---|---|---|
| `manager.exe` | `credential-manager.exe` | a isca rodou |
| `ausente;` | `credential-ausente` | a isca rodou |
| `!git credential-ausente` | `credential-ausente` | a isca rodou |
| `$NOMEAJ`, com `NOMEAJ=ausente` | `credential-ausente` | a isca rodou |
| `ausente`, `Ausente`, `a=b`, `1password` (controle) | o nome correspondente | a isca não rodou |

- Severidade alta: falha de segurança no requisito do item. Pede quem já escreva na cópia e um ajudante ausente na config global. Responsável: `tech-lead` (autor).
- Os pareceres de review e de segurança chegaram à mesma falha e propõem zerar os `alias.*` que a cópia tem, sem deduzir o nome; não testei esse conserto.
- Pede um teste por forma, nas três leituras, e o mutante correspondente. A frase do changelog só fica verdadeira com o conserto.

## O que não verifiquei
- Só o git 2.53.0; o CI usa outra versão, e a sonda do A3 não rodou nela.
- A leitura do `origin` real e o `forge-check pr` na base e no head, medidos na rodada anterior, não foram refeitos.
- Acessibilidade e E2E de tela: não se aplicam.
- Sem arquivo em `docs/qa/bugs/`: o brief limita o envio a este parecer; os passos estão acima.
