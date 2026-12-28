---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-rede-sem-http-da-copia
commit: 8fb7ed7ec40f2f2263dcac1e3906f3294e063dad
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049 E1.4290 (PR 1902, revalidação da leitura de rede sem o http da cópia)

Gatilhos: controle do Forge (`bin/forge_pareceres.py`, arquivo protegido), segredos e configuração (credencial e TLS da leitura de rede).

Delta lido: `f1a10286..8fb7ed7e`, no domínio só `bin/forge_pareceres.py`. A rodada anterior fica no git.

## Afrouxamento
afrouxamento real: não. O delta só faz a chave sem valor manter o sentido que o git lhe dá, preenche padrões de chaves numéricas e acrescenta um aviso na falha. Onde o usuário liga a conferência do certificado sem escrever o valor, a leitura ficou mais estrita que antes. O rótulo é pedido só porque o arquivo é de controle.

## Achado anterior
- A1: fechado (`bin/forge_pareceres.py:454`). O mesmo caso, contra servidor local, na forma geral e na forma por endereço: as três leituras (`git_lido`, `forge-check` e `forge-contador`) recusam o certificado sem que nenhum pedido chegue ao servidor. Na versão anterior, a mesma sonda passava no `forge-check` e no `forge-contador`. Teste: `test_chave_do_usuario_sem_valor`.

## O resto do delta
- **Chave sem valor na cópia** (`bin/forge_pareceres.py:455`): conta como ligada, que é como o git a lê; não abre caminho para a cópia desligar a conferência.
- **Aviso novo do `git_lido`** (`bin/forge_pareceres.py:440`): sai só na falha e só com chave trocada. Com segredo e caractere de controle no meio do nome da chave, nada disso apareceu no texto.
- **Padrões numéricos** (`bin/forge_pareceres.py:53`): não tocam credencial, proxy nem TLS.

## Os dois pontos vistos pelo autor
Avaliados; nenhum é bloqueante nem regressão deste delta. O detalhe e a correção sugerida foram entregues à coordenação, para cartão próprio.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodado aqui: `tests/test_rede_sem_http_da_copia.py` (14 testes, OK), mais sondas contra servidores locais no head e na versão anterior. Suíte e mutação: as do CI do head. Medido só em Linux, com git 2.53; as chaves que só existem no git 2.54 ou mais novo não foram exercitadas aqui.

- ci: 8fb7ed7ec40f2f2263dcac1e3906f3294e063dad verde
