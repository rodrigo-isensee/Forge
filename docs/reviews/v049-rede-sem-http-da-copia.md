---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-rede-sem-http-da-copia
commit: f1a10286d69bce5bc90989b45b9badd06f917754
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, PR 1902 (E1.4219, parecer da E1.4272)

## Achados
- A1 (recomendado) bin/forge_pareceres.py:487 · chave booleana de http que o usuário grava sem valor é repassada como vazia e perde o sentido (reproduzido em servidor local; na base o resultado é o mesmo). Repassar a chave sem valor como `true`, com um caso em `test_valor_de_cada_chave`.

## Parecer
Aprovado, com um achado recomendado. As três leituras de rede (`git_lido`, `git()` do `forge-check` e `forge-contador`) passam por um ponto só, `http_do_usuario`, e usam o http, o proxy e os ganchos de quem as roda. É um comportamento só, com 88 linhas novas em `bin/`, dentro do teto de 150.

afrouxamento real: não. Nenhuma chave da cópia passou a valer, e as de http, de proxy e de gancho deixaram de valer. O que segue da cópia (a chave que só restringe e o cabeçalho do checkout do CI) já valia. A única leitura nova é a do `git_lido`, que aceita o proxy e a autoridade do TLS da configuração global de quem roda, a mesma fonte de onde já vinha a credencial.

O A1 é o mesmo da revisão de segurança. Não reprova porque pede uma forma rara na configuração de quem roda, não piora nada em relação à base e não atinge o `git_lido`. Por ser também recomendado de segurança, é corrigido antes da junção (`R-REVIEW`).

### As perguntas do brief
**1. ssh, `file://` e o `insteadOf` de quem roda seguem?** Sim. Com chaves de http e de proxy na cópia, as três leituras passam por `file://`, `ssh://` e endereço curto de ssh. O `insteadOf` global segue no `forge-check` e no `forge-contador`. O `git_lido` não o lê, por decisão anterior (docstring de `config_repassada`), e a base dá os mesmos resultados nas mesmas sondas.

**2. O CI autentica como antes?** Sim. O checkout do CI (v4.4.0) grava a credencial no cabeçalho extra de http da cópia, a única chave que `http_do_usuario` deixa sem olhar o valor. A sonda não gera troca para ela, e há mutante declarado para essa guarda, morto no CI.

**3. A montagem de `tests/test_forge_pareceres.py` prova menos?** Não. Só mudou de onde vem a confiança no servidor de teste: da cópia para a configuração do usuário, com o endereço no certificado. Os testes que usam esse servidor ainda exigem que o pedido chegue a ele, então falha de TLS os derruba em vez de passar em silêncio. Nenhuma afirmação saiu. O caso oposto, a cópia que afrouxa o TLS, ganhou teste próprio no módulo novo.

**4. A prova do CI basta sem os logs locais?** Basta. Lidos os logs do run 52353896982, tentativa 1, no head revisado: as dez partes da suíte em `OK` (uma com um teste pulado) e as seis specs do diff com os 45 mutantes mortos, entre eles os 19 novos. Dois dos novos morreram por erro do teste declarado, não por afirmação: o que tira a guarda da configuração ilegível e o que lê um proxy ausente do ambiente. Vale, porque sem a guarda o código quebra ali e, sem o mutante, o teste passa. O CI usa git 2.56, em que o gancho por configuração tem efeito; a máquina local, com 2.53, não o provaria.

**5. Os três mutantes antigos realinhados provam o mesmo?** Sim. Só o texto procurado acompanhou a linha nova; a guarda e o teste são os mesmos, e os três morreram no CI.

### Provas
- `python3 -m unittest tests.test_rede_sem_http_da_copia`: 13 testes, `OK`.
- `python3 -m unittest tests.test_forge_pareceres`: 250 testes, `OK`.
- Sondas das perguntas 1 e 2 e do A1 em pasta temporária, com servidores e repositórios locais; as da pergunta 1 também na base 8ba91a49d.
- A suíte e a mutação não foram rodadas aqui.

- ci: f1a10286d69bce5bc90989b45b9badd06f917754 verde
