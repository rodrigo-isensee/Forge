---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-sem-programa-da-copia
commit: d327d4309e61f874cca6ad1d486e01194794d29c
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: `git_lido` sem programa da config da cópia (PR 1689, E1.3587, volta 2)

## Achados
- A6 (bloqueante) bin/forge_pareceres.py:380 · ajudante global ausente com ponto no nome (`manager.exe`): `alias.credential-manager.exe` é chave válida, mas o filtro a trata como inválida e não a zera; o apelido da cópia executa (S1). Zere os `alias.*` que a cópia tem, sem deduzir o nome pelo valor
- A7 (bloqueante) changelog.d/v049-git-lido-sem-programa-da-copia.md:2 · o fragmento diz, sem ressalva, que o apelido `credential-<nome>` de ajudante não instalado não executa; S1 a S3 mostram que executa. A frase fica verdadeira com o conserto do A6
- A5 (recomendado) bin/forge_pareceres.py:427 · segue aberto: o motivo do `fetch` se perde, e a Recusa diz só que o commit falta depois dele. O corpo do PR o deixa para fatia própria

## Sondas
- S1 · git 2.53.0, `credential fill` com `credential.helper=manager.exe`, o par `.command` que o código põe e o apelido `alias.credential-manager.exe` na cópia · espera: a isca não roda · obtido: a isca rodou
- S2 · o mesmo com `credential.helper=ausente;` e o apelido `alias.credential-ausente` na cópia · espera: a isca não roda · obtido: a isca rodou
- S3 · o mesmo com `credential.helper=!git credential-ausente`, que o código deixa sem par, e o apelido `alias.credential-ausente` na cópia · espera: a isca não roda · obtido: a isca rodou

## Parecer
**Reprovado.** O conserto cobre os nomes comuns, mas não todo ajudante repassado, que é o requisito desta volta. O parecer da segurança (E1.3588) chegou à mesma falha no `git_lido`; aqui ela foi reproduzida à parte, com o `git` puro.

**Causa do A6.** A linha 380 só zera `alias.<nome>` quando o nome tem letras, números e hífen. O comentário diz que com outro caractere a chave é inválida. Isso vale para o sublinhado, não para o ponto: o git lê `credential-manager` como subseção e `exe` como variável. A forma com `.command`, a única posta nesse caso, não barra o apelido no git 2.53.0.

**Correção sugerida, a mesma da segurança.** Em `git_lido`, junto de `zerados` (linha 402), leia os nomes `alias.*` da cópia com `config -z --name-only --get-regexp` e passe cada um por `--config-env`, com uma variável que valha `!false`. O nome vem do git, então nunca é inválido, e o valor do ajudante deixa de importar. Com isso:
- o laço da `config_repassada` e o `shlex` ficam redundantes; retire-os com os seus mutantes, se os testes seguirem verdes;
- guarde o código de saída acima de 1 dessa leitura, como a dos filtros, com teste e mutante;
- leve S1 a S3 aos testes, nas três leituras (`ls-remote`, `fetch` e `lista_fechada`).

Na sonda, zerar a chave com ponto por `--config-env` impediu a isca de rodar. O conserto inteiro não foi testado aqui.

**Afrouxamento real: não.** O delta só acrescenta restrição; nenhuma guarda saiu, nenhum teste perdeu asserção e `tests/config.json` não mudou.

## Revalidação
Delta lido, pelo `forge-check parecer delta`: `53f69a646735fdec0967ff7b32c9f64057ebe050..2e6f308753e911480934d360146cecda5cdade1d`. De `d327d4309` a `2e6f30875` só muda o parecer da segurança.

| Pergunta do pedido | Resposta |
|---|---|
| O apelido sai zerado para todo ajudante repassado? | Não: falta o nome com ponto (S1), com `;` colado (S2) e a forma `!git <nome>` (S3) |
| Nas duas formas? | Sim para letras, números e hífen. Com sublinhado, só a `.command`, e isso basta: a outra é chave inválida |
| Por URL? | Sim, com teste e mutante |
| O instalado, o `store` e a forma com `!` seguem? | Sim: o teste confere que a senha de cada um chega ao servidor, com o apelido na cópia |
| O fragmento diz só o que foi provado? | Não (A7) |

- **`help.autocorrect=0`:** correto e necessário; tem teste e mutante.
- **A1 a A4 das rodadas anteriores:** seguem resolvidos; o delta não toca neles.
- **S2 e a variável do shell** estão declaradas no corpo do PR como não cobertas. A S1 e a S3 não estão.

### O que foi conferido
- As classes `GitLidoSemProgramaDaCopia` e `ListaFechada`: 48 testes verdes, com o git 2.53.0.
- CI do `d327d4309` (run 51461750112): suíte (10 partes), instalação e mutação das duas specs verdes. O `catraca` espera o rótulo e não pesou no veredito.

### O que não foi conferido
- As sondas daqui usam o `git` puro com os pares que o código monta, sem executar o módulo da cópia. A execução pelo `git_lido`, nas três leituras, é a sonda da segurança.
- O ajudante com variável do shell não foi sondado aqui.
- O nome com ponto no git do CI não foi verificado.
- O log da mutação não foi lido, só o resultado dos dois jobs.

- ci: d327d4309e61f874cca6ad1d486e01194794d29c verde
