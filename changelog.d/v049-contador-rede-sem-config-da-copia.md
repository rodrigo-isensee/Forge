### Corrigido
- forge-contador: a leitura da develop do origin usa o ssh, a credencial e os ganchos da configuração do usuário, não os da configuração local da cópia; se a leitura falha por isso, o erro diz a chave que não valeu. Numa cópia parcial cujo plugin.json não se lê, sai erro claro em vez de uma versão estimada pela marca (GIT-LIDO-CONFIG-DA-COPIA, v049 E1.4175)
